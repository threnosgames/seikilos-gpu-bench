#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# RTX 3060 GPU Unlock Lab - stok (kilitli) durumun GERCEK performans olcumunu alir ve JSON'a yazar.
"""
benchmark_baseline.py - RTX3060 GPU Unlock Lab
==============================================

NE YAPAR
--------
Kurulu NVIDIA surucusunun kendi cuBLAS/cuDART kutuphanelerini (ctypes ile) kullanarak
GERCEK GEMM olcumleri alir. Ek paket kurmaz, internetten indirme yapmaz, sistem ayari
degistirmez, GPU'ya yazmaz. Sadece VRAM'de gecici tampon ayirir ve serbest birakir.

NEDEN BU OLCUM
--------------
GPU Unlock, FP16/BF16 matris carpiminda FP32 biriktirme (accumulate) yolunun komut
gonderme hizini iki katina cikarir. Bu yuzden olculmesi gereken tek yol
"FP16 veya BF16 girdi + FP32 biriktirme" GEMM yoludur. Asagidaki iki yol KONTROL'dur
ve unlock'tan etkilenmemeleri gerekir:

    fp16_fp32acc   ASIL YOL   - unlock'tan etkilenir
    bf16_fp32acc   ASIL YOL   - unlock'tan etkilenir
    tf32           ASIL YOL   - unlock'tan etkilenir (kart destekliyorsa)
    fp16_fp16acc   KONTROL    - degismemeli (x1.00)
    fp32           KONTROL    - degismemeli (x1.00)

Kontroller sabit kalirken asil yollarin artmasi, olcumun gercek etki oldugunu gosterir.

KULLANIM
--------
    python benchmark_baseline.py                     # tam olcum (4096^3, 30 tur)
    python benchmark_baseline.py --quick             # hizli (2048^3, 10 tur)
    python benchmark_baseline.py --size 8192 --iters 20
    python benchmark_baseline.py --paths fp16_fp32acc bf16_fp32acc
    python benchmark_baseline.py --label "stok-kapali-SecureBoot"
    python benchmark_baseline.py --dll-dir "C:/.../cuda_v13"
    python benchmark_baseline.py --list-dlls         # sadece kutuphane kesfi
    python benchmark_baseline.py --check             # GPU'ya dokunmadan ortam kontrolu

CIKTI
-----
    results/benchmark_baseline_<etiket>_<zaman>.json

UYARI
-----
Bu betik GERCEK olcum uretir. benchmark_compare.py, JSON icindeki "provenance"
alani "measured" ise gercek, "sample" ise ornek veri oldugunu acikca yazar.
Iki seviyeyi asla karistirmayin.
"""

from __future__ import annotations

import argparse
import ctypes
import ctypes.util
import json
import os
import platform
import statistics
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Konsol kodlamasi (Turkce karakterler bozulmasin)
# ---------------------------------------------------------------------------
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

TOOL_VERSION = "1.0.1-mgpu"  # 1.0.0 + coklu GPU telemetri duzeltmesi (GEMM kodu ayni)

# ---------------------------------------------------------------------------
# cuBLAS / CUDA sabitleri
# ---------------------------------------------------------------------------
CUBLAS_OP_N = 0
CUBLAS_OP_T = 1

# cudaDataType
CUDA_R_32F = 0
CUDA_R_16F = 2
CUDA_R_16BF = 14

# cublasComputeType_t
CUBLAS_COMPUTE_16F = 64
CUBLAS_COMPUTE_32F = 68
CUBLAS_COMPUTE_32F_FAST_TF32 = 77

# cublasMath_t
CUBLAS_DEFAULT_MATH = 0
CUBLAS_PEDANTIC_MATH = 2
CUBLAS_TF32_TENSOR_OP_MATH = 3

CUBLAS_GEMM_DEFAULT = -1

# NVML
NVML_TEMPERATURE_GPU = 0
NVML_CLOCK_SM = 1

# ---------------------------------------------------------------------------
# Olcum yollari
# ---------------------------------------------------------------------------
PATHS = {
    "fp16_fp32acc": {
        "aciklama": "FP16 girdi + FP32 biriktirme (ASIL YOL - unlock'tan etkilenir)",
        "a_type": CUDA_R_16F, "b_type": CUDA_R_16F, "c_type": CUDA_R_32F,
        "compute": CUBLAS_COMPUTE_32F, "math": CUBLAS_DEFAULT_MATH,
        "alpha": 1.0, "beta": 0.0, "role": "primary",
    },
    "bf16_fp32acc": {
        "aciklama": "BF16 girdi + FP32 biriktirme (ASIL YOL - unlock'tan etkilenir)",
        "a_type": CUDA_R_16BF, "b_type": CUDA_R_16BF, "c_type": CUDA_R_32F,
        "compute": CUBLAS_COMPUTE_32F, "math": CUBLAS_DEFAULT_MATH,
        "alpha": 1.0, "beta": 0.0, "role": "primary",
    },
    "tf32": {
        "aciklama": "TF32 girdi + FP32 biriktirme (ASIL YOL - unlock'tan etkilenir)",
        "a_type": CUDA_R_32F, "b_type": CUDA_R_32F, "c_type": CUDA_R_32F,
        # v3 (QA_V2 P2-2): TF32 icin belgelenmis yol CUBLAS_COMPUTE_32F_FAST_TF32
        # hesaplama tipidir. v2, kullanimdan kaldirilmis olan "COMPUTE_32F +
        # TF32 math mode" kombinasyonunu kullaniyordu ve FAST_TF32 sabiti
        # tanimli olmasina ragmen hic kullanilmiyordu.
        "compute": CUBLAS_COMPUTE_32F_FAST_TF32, "math": CUBLAS_DEFAULT_MATH,
        "alpha": 1.0, "beta": 0.0, "role": "primary",
    },
    "fp16_fp16acc": {
        "aciklama": "FP16 girdi + FP16 biriktirme (KONTROL - degismemeli)",
        "a_type": CUDA_R_16F, "b_type": CUDA_R_16F, "c_type": CUDA_R_16F,
        "compute": CUBLAS_COMPUTE_16F, "math": CUBLAS_DEFAULT_MATH,
        "alpha": 1.0, "beta": 0.0, "role": "control",
    },
    "fp32": {
        "aciklama": "Saf FP32 GEMM, TF32 kapali (KONTROL - degismemeli)",
        "a_type": CUDA_R_32F, "b_type": CUDA_R_32F, "c_type": CUDA_R_32F,
        "compute": CUBLAS_COMPUTE_32F, "math": CUBLAS_PEDANTIC_MATH,
        "alpha": 1.0, "beta": 0.0, "role": "control",
    },
}

DEFAULT_PATHS = ["fp16_fp32acc", "bf16_fp32acc", "fp16_fp16acc", "fp32"]
ALL_PATHS = list(PATHS.keys())


# ---------------------------------------------------------------------------
# DLL kesfi
# ---------------------------------------------------------------------------
def _candidate_dirs(explicit: str | None) -> list[Path]:
    dirs: list[Path] = []
    if explicit:
        dirs.append(Path(explicit))
    env = os.environ.get("GPU_UNLOCK_DLL_DIR")
    if env:
        dirs.append(Path(env))

    local = Path(os.environ.get("LOCALAPPDATA", ""))
    candidates = [
        local / "Programs" / "Ollama" / "lib" / "ollama" / "cuda_v13",
        local / "Programs" / "Ollama" / "lib" / "ollama" / "cuda_v12",
        local / "Programs" / "Ollama" / "lib" / "ollama" / "cuda_v11",
        Path(r"C:\Windows\System32"),
        Path(r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA"),
    ]
    # CUDA toolkit surum klasorleri (bin ve bin\x64)
    for tk in candidates:
        if tk.is_dir() and "GPU Computing Toolkit" in str(tk):
            for ver in sorted(tk.iterdir(), reverse=True):
                if ver.is_dir():
                    candidates.append(ver / "bin")
                    candidates.append(ver / "bin" / "x64")
    for c in candidates:
        if c.is_dir():
            dirs.append(c)
    # PATH uzerindeki klasorler
    for p in os.environ.get("PATH", "").split(os.pathsep):
        if p and Path(p).is_dir() and ("cuda" in p.lower() or "nvidia" in p.lower()):
            dirs.append(Path(p))
    # tekrarlari at
    seen, out = set(), []
    for d in dirs:
        key = str(d).lower()
        if key not in seen:
            seen.add(key)
            out.append(d)
    return out


def _add_dll_dirs(dirs: list[Path]) -> None:
    """Windows'ta DLL arama yoluna ekler (Python 3.8+ guvenli mod)."""
    for d in dirs:
        try:
            os.add_dll_directory(str(d))
        except (AttributeError, OSError):
            pass


def _find_dll(patterns: list[str], dirs: list[Path]) -> Path | None:
    for d in dirs:
        for pat in patterns:
            hits = sorted(d.glob(pat))
            if hits:
                # cuda_v13 gibi yuksek surumu tercih et
                return hits[-1]
    return None


def discover_libraries(explicit: str | None) -> dict:
    dirs = _candidate_dirs(explicit)
    _add_dll_dirs(dirs)
    found = {
        "search_dirs": [str(d) for d in dirs],
        "cudart": None,
        "cublas": None,
        "cublasLt": None,
        "nvml": None,
    }
    p = _find_dll(["cudart64_*.dll"], dirs)
    if p:
        found["cudart"] = str(p)
    p = _find_dll(["cublas64_*.dll"], dirs)
    if p:
        found["cublas"] = str(p)
    p = _find_dll(["cublasLt64_*.dll"], dirs)
    if p:
        found["cublasLt"] = str(p)
    p = _find_dll(["nvml.dll"], dirs)
    if p:
        found["nvml"] = str(p)
    return found


# ---------------------------------------------------------------------------
# ctypes sarmalayicilari
# ---------------------------------------------------------------------------
class Cudart:
    def __init__(self, path: str):
        self.lib = ctypes.CDLL(path)
        self.lib.cudaMalloc.argtypes = [ctypes.POINTER(ctypes.c_void_p), ctypes.c_size_t]
        self.lib.cudaMalloc.restype = ctypes.c_int
        self.lib.cudaFree.argtypes = [ctypes.c_void_p]
        self.lib.cudaFree.restype = ctypes.c_int
        self.lib.cudaMemset.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_size_t]
        self.lib.cudaMemset.restype = ctypes.c_int
        self.lib.cudaMemcpy.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int]
        self.lib.cudaMemcpy.restype = ctypes.c_int
        self.lib.cudaDeviceSynchronize.argtypes = []
        self.lib.cudaDeviceSynchronize.restype = ctypes.c_int
        self.lib.cudaGetDeviceCount.argtypes = [ctypes.POINTER(ctypes.c_int)]
        self.lib.cudaGetDeviceCount.restype = ctypes.c_int
        self.lib.cudaSetDevice.argtypes = [ctypes.c_int]
        self.lib.cudaSetDevice.restype = ctypes.c_int
        self.lib.cudaMemGetInfo.argtypes = [ctypes.POINTER(ctypes.c_size_t), ctypes.POINTER(ctypes.c_size_t)]
        self.lib.cudaMemGetInfo.restype = ctypes.c_int
        self.lib.cudaGetErrorString.argtypes = [ctypes.c_int]
        self.lib.cudaGetErrorString.restype = ctypes.c_char_p

    def err(self, code: int, where: str) -> None:
        if code != 0:
            msg = self.lib.cudaGetErrorString(code)
            msg = msg.decode("utf-8", "replace") if msg else "?"
            raise RuntimeError(f"{where} basarisiz: cudaError {code} ({msg})")

    def device_count(self) -> int:
        n = ctypes.c_int(0)
        self.err(self.lib.cudaGetDeviceCount(ctypes.byref(n)), "cudaGetDeviceCount")
        return n.value

    def mem_info(self) -> tuple[int, int]:
        free, total = ctypes.c_size_t(0), ctypes.c_size_t(0)
        self.err(self.lib.cudaMemGetInfo(ctypes.byref(free), ctypes.byref(total)), "cudaMemGetInfo")
        return free.value, total.value

    def malloc(self, nbytes: int) -> ctypes.c_void_p:
        ptr = ctypes.c_void_p()
        self.err(self.lib.cudaMalloc(ctypes.byref(ptr), nbytes), "cudaMalloc")
        return ptr

    def free(self, ptr, where: str = "cudaFree") -> None:
        # v3 (QA_V2 P1-2): donus kodu artik kontrol edilir. Sessiz bellek
        # sizintisi bir sonraki olcumun VRAM'ini bozabilir.
        if ptr:
            code = self.lib.cudaFree(ptr)
            if code != 0:
                raise RuntimeError(f"{where} basarisiz, cudaError {code}")

    def memset(self, ptr, value: int, nbytes: int) -> None:
        self.err(self.lib.cudaMemset(ptr, value, nbytes), "cudaMemset")

    def sync(self) -> None:
        self.err(self.lib.cudaDeviceSynchronize(), "cudaDeviceSynchronize")


class Cublas:
    def __init__(self, path: str):
        self.lib = ctypes.CDLL(path)
        self.handle = ctypes.c_void_p()
        self.lib.cublasCreate_v2.argtypes = [ctypes.POINTER(ctypes.c_void_p)]
        self.lib.cublasCreate_v2.restype = ctypes.c_int
        self.lib.cublasDestroy_v2.argtypes = [ctypes.c_void_p]
        self.lib.cublasDestroy_v2.restype = ctypes.c_int
        self.lib.cublasSetMathMode.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self.lib.cublasSetMathMode.restype = ctypes.c_int
        self.lib.cublasGetVersion_v2.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
        self.lib.cublasGetVersion_v2.restype = ctypes.c_int
        self.lib.cublasGemmEx.argtypes = [
            ctypes.c_void_p,                    # handle
            ctypes.c_int, ctypes.c_int,         # transa, transb
            ctypes.c_int, ctypes.c_int, ctypes.c_int,   # m, n, k
            ctypes.c_void_p,                    # alpha
            ctypes.c_void_p, ctypes.c_int, ctypes.c_int,  # A, Atype, lda
            ctypes.c_void_p, ctypes.c_int, ctypes.c_int,  # B, Btype, ldb
            ctypes.c_void_p,                    # beta
            ctypes.c_void_p, ctypes.c_int, ctypes.c_int,  # C, Ctype, ldc
            ctypes.c_int, ctypes.c_int,         # computeType, algo
        ]
        self.lib.cublasGemmEx.restype = ctypes.c_int
        code = self.lib.cublasCreate_v2(ctypes.byref(self.handle))
        if code != 0:
            raise RuntimeError(f"cublasCreate_v2 basarisiz: {code}")

    def version(self) -> int:
        v = ctypes.c_int(0)
        if self.lib.cublasGetVersion_v2(self.handle, ctypes.byref(v)) == 0:
            return v.value
        return -1

    def set_math(self, mode: int) -> None:
        code = self.lib.cublasSetMathMode(self.handle, mode)
        if code != 0:
            raise RuntimeError(f"cublasSetMathMode basarisiz: {code}")

    def gemm_ex(self, m, n, k, alpha_ptr, a, a_type, lda,
                b, b_type, ldb, beta_ptr, c, c_type, ldc, compute, algo) -> int:
        return self.lib.cublasGemmEx(
            self.handle, CUBLAS_OP_N, CUBLAS_OP_N,
            m, n, k,
            alpha_ptr,
            a, a_type, lda,
            b, b_type, ldb,
            beta_ptr,
            c, c_type, ldc,
            compute, algo,
        )

    def close(self) -> None:
        if self.handle:
            self.lib.cublasDestroy_v2(self.handle)
            self.handle = ctypes.c_void_p()


class Nvml:
    """Guc / sicaklik / saat ornekleyici. Yoksa sessizce devre disi kalir."""

    class Utilization(ctypes.Structure):
        _fields_ = [("gpu", ctypes.c_uint), ("memory", ctypes.c_uint)]

    def __init__(self, path: str | None):
        self.ok = False
        self.err_msg = ""
        if not path:
            self.err_msg = "nvml.dll bulunamadi"
            return
        try:
            self.lib = ctypes.CDLL(path)
            self.lib.nvmlInit_v2.restype = ctypes.c_int
            if self.lib.nvmlInit_v2() != 0:
                self.err_msg = "nvmlInit_v2 basarisiz"
                return
            self.lib.nvmlDeviceGetHandleByIndex_v2.argtypes = [ctypes.c_uint, ctypes.POINTER(ctypes.c_void_p)]
            self.lib.nvmlDeviceGetHandleByIndex_v2.restype = ctypes.c_int
            h = ctypes.c_void_p()
            if self.lib.nvmlDeviceGetHandleByIndex_v2(int(os.environ.get("SEIKILOS_NVML_INDEX", os.environ.get("GPUQA_NVML_INDEX", "0"))), ctypes.byref(h)) != 0:
                self.err_msg = "nvmlDeviceGetHandleByIndex_v2 basarisiz"
                return
            self.dev = h
            self.lib.nvmlDeviceGetPowerUsage.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint)]
            self.lib.nvmlDeviceGetPowerUsage.restype = ctypes.c_int
            self.lib.nvmlDeviceGetTemperature.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_uint)]
            self.lib.nvmlDeviceGetTemperature.restype = ctypes.c_int
            self.lib.nvmlDeviceGetClockInfo.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_uint)]
            self.lib.nvmlDeviceGetClockInfo.restype = ctypes.c_int
            self.lib.nvmlDeviceGetUtilizationRates.argtypes = [ctypes.c_void_p, ctypes.POINTER(Nvml.Utilization)]
            self.lib.nvmlDeviceGetUtilizationRates.restype = ctypes.c_int
            self.lib.nvmlDeviceGetName.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint]
            self.lib.nvmlDeviceGetName.restype = ctypes.c_int
            self.ok = True
        except Exception as exc:  # pragma: no cover
            self.err_msg = f"NVML yuklenemedi: {exc}"

    def _u(self, fn, *args):
        v = ctypes.c_uint(0)
        try:
            if fn(*args, ctypes.byref(v)) == 0:
                return v.value
        except Exception:
            pass
        return None

    def power_w(self):
        v = self._u(self.lib.nvmlDeviceGetPowerUsage, self.dev)
        return None if v is None else v / 1000.0

    def temp_c(self):
        return self._u(self.lib.nvmlDeviceGetTemperature, self.dev, NVML_TEMPERATURE_GPU)

    def clock_sm_mhz(self):
        return self._u(self.lib.nvmlDeviceGetClockInfo, self.dev, NVML_CLOCK_SM)

    def util_gpu(self):
        u = Nvml.Utilization()
        try:
            if self.lib.nvmlDeviceGetUtilizationRates(self.dev, ctypes.byref(u)) == 0:
                return u.gpu
        except Exception:
            pass
        return None

    def name(self):
        try:
            buf = ctypes.create_string_buffer(128)
            if self.lib.nvmlDeviceGetName(self.dev, buf, 128) == 0:
                raw = buf.value
                return raw.decode("utf-8", "replace") if isinstance(raw, bytes) else str(raw)
        except Exception:
            pass
        return None


class Sampler(threading.Thread):
    """Olcum boyunca guc/sicaklik/saat ornekler."""

    def __init__(self, nvml: Nvml, interval: float = 0.02):
        super().__init__(daemon=True)
        self.nvml = nvml
        self.interval = interval
        self.stop_event = threading.Event()
        self.samples = {"power_w": [], "temp_c": [], "clock_sm_mhz": [], "util_gpu": []}

    def run(self):
        while not self.stop_event.is_set():
            if self.nvml and self.nvml.ok:
                for key, fn in (("power_w", self.nvml.power_w),
                                ("temp_c", self.nvml.temp_c),
                                ("clock_sm_mhz", self.nvml.clock_sm_mhz),
                                ("util_gpu", self.nvml.util_gpu)):
                    v = fn()
                    if v is not None:
                        self.samples[key].append(v)
            self.stop_event.wait(self.interval)

    def stop(self):
        self.stop_event.set()
        self.join(timeout=3)

    def summary(self) -> dict:
        out = {}
        for k, vals in self.samples.items():
            if vals:
                out[k] = {
                    "ortalama": round(statistics.fmean(vals), 2),
                    "en_yuksek": round(max(vals), 2),
                    "ornek_sayisi": len(vals),
                }
        return out


# ---------------------------------------------------------------------------
# Yardimcilar
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Deterministik test verisi ve sayisal dogrulama
# ---------------------------------------------------------------------------
# v2'de doldurma islemi "makul" ama dogrulanamaz bit desenleri kullaniyordu ve
# cudaMemcpy donus kodlari yok sayiliyordu: kopyalama basarisiz olsaydi A/B
# baslatilmamis bellek icerir, saglik kontrolu cop veriyle de "dolu" gorunurdu
# (QA_V2 P1-2). v3 deterministik TAM SAYI verisi kullanir; boylece sonuc numpy
# referansiyla karsilastirilabilir. Tam sayilar fp16/bf16/fp32'de birebir
# temsil edilir, yani referans hesabi belirsizlik tasimaz.
#
# Deger araligi {1, 2} secildi. Gerekce:
#   - Her iki deger fp16, bf16 ve fp32'de BIREBIR temsil edilir -> referans
#     hesabi belirsizlik tasimaz.
#   - fp16 CIKISLI yolda tasma olmaz: bir cikis elemani en fazla
#     size * 2 * 2 = 4*size olur. 16384^3 icin bile 65536 ~ fp16 sinirinda
#     kalir; varsayilan 4096 icin 16384 (fp16 max 65504'un cok altinda).
#   - Daha once 1..7 kullanildi ve 4096^3'te toplam ~200704'e cikip fp16'yi
#     TASIRIYORDU (inf). Bu, sessizce bozuk veri demekti.
TEST_VALUE_MOD = 2
TEST_VALUE_BASE = 1


def _numpy_or_none():
    try:
        import numpy as np  # noqa: WPS433
        return np
    except Exception:
        return None


def _det_values(np, count: int, offset: int = 0):
    """{1, 2} degerlerinden olusan deterministik dizi. Her formatta birebir."""
    return ((np.arange(count, dtype=np.uint32) + offset) % TEST_VALUE_MOD) + TEST_VALUE_BASE


def build_host_array(count: int, kind: str, offset: int = 0):
    """
    Verilen tip icin deterministik host dizisi uretir.
    offset, A ve B'nin FARKLI olmasini saglar (bkz. numeric_verify aciklamasi).
    Donen nesnenin .tobytes() cihaza kopyalanacak baytlari verir.
    """
    np = _numpy_or_none()
    if np is None:
        raise RuntimeError("numpy gerekli (deterministik test verisi icin)")
    vals = _det_values(np, count, offset)
    if kind == "fp32":
        return vals.astype(np.float32)
    if kind == "fp16":
        return vals.astype(np.float16)
    if kind == "bf16":
        # bf16 = float32'nin ust 16 biti. 1..7 tam sayilari icin birebir.
        return (vals.astype(np.float32).view(np.uint32) >> 16).astype(np.uint16)
    raise ValueError(f"bilinmeyen kind: {kind}")


def dtype_kind(cuda_type: int) -> str:
    return {CUDA_R_32F: "fp32", CUDA_R_16F: "fp16", CUDA_R_16BF: "bf16"}[cuda_type]


def decode_device_buffer(np, raw: bytes, cuda_type: int):
    """Cihazdan okunan ham baytlari float32 numpy matrisine cevirir."""
    if cuda_type == CUDA_R_32F:
        return np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    if cuda_type == CUDA_R_16F:
        return np.frombuffer(raw, dtype=np.float16).astype(np.float64)
    if cuda_type == CUDA_R_16BF:
        u16 = np.frombuffer(raw, dtype=np.uint16).astype(np.uint32)
        return (u16 << 16).view(np.float32).astype(np.float64)
    raise ValueError(f"bilinmeyen cuda_type: {cuda_type}")


def host_fill(cudart: Cudart, ptr, nbytes: int, kind: str, offset: int = 0) -> str:
    """
    Tamponu deterministik test verisiyle doldurur.
    v3: cudaMemcpy donus kodu KONTROL EDILIR; hata varsa istisna atilir.
    """
    es = 4 if kind == "fp32" else 2
    arr = build_host_array(nbytes // es, kind, offset)
    raw = arr.tobytes()
    if len(raw) < nbytes:
        raise RuntimeError(f"host_fill: kaynak {len(raw)} bayt, gereken {nbytes} bayt")
    src = ctypes.create_string_buffer(raw[:nbytes], nbytes)
    code = cudart.lib.cudaMemcpy(ptr, ctypes.cast(src, ctypes.c_void_p), nbytes, 4)
    if code != 0:
        raise RuntimeError(f"host_fill: cudaMemcpy(H2D) basarisiz, cudaError {code}")
    return f"deterministik tam sayi ({kind})"


def read_back(cudart: Cudart, ptr, nbytes: int) -> bytes:
    """Cihazdan host'a kopyalar. v3: donus kodu KONTROL EDILIR."""
    dst = ctypes.create_string_buffer(nbytes)
    code = cudart.lib.cudaMemcpy(ctypes.cast(dst, ctypes.c_void_p), ptr, nbytes, 2)
    if code != 0:
        raise RuntimeError(f"read_back: cudaMemcpy(D2H) basarisiz, cudaError {code}")
    return dst.raw


def numeric_verify(cudart: "Cudart", cublas: "Cublas", spec: dict,
                   size: int = 256) -> dict:
    """
    Bir olcum yolunun GERCEKTEN dogru hesap yaptigini kanitlar.

    Yontem:
      1. Deterministik tam sayi A ve B uret. A ile B BILEREK FARKLIDIR.
      2. Tek bir GEMM calistir.
      3. Sonucu numpy referansiyla (float64) karsilastir.
      4. En buyuk / ortalama bagil hata ve checksum esiklerin altinda mi bak.

    COLUMN-MAJOR NOTU (v3'te bulunan onemli nokta)
    ----------------------------------------------
    cuBLAS varsayilan olarak KOLON-major calisir; numpy dizileri ise SATIR-major.
    Bir numpy dizisinin ham baytlari cihaza kopyalandiginda cuBLAS onu devrik
    gorur. Yani opA=opB=N ile cagrilan GEMM, numpy terimleriyle

        C_np = B_np @ A_np        (A^T @ B^T'nin satir-major karsiligi)

    hesaplar. A ve B ayni veriyle doldurulursa bu takas GORUNMEZ. v2'de tam
    olarak boyleydi: A ve B ayni diziden geliyordu, dolayisiyla dogrulama
    transpoze hatasini maskeliyordu. v3'te A ve B farklidir ve referans
    B_np @ A_np olarak hesaplanir; boylece konvansiyon degisirse test kirilir.

    Zamanlama acisindan fark yoktur: A^T B^T ayni FLOP ve ayni erisim deseni.
    Yalnizca sayisal dogrulamanin referansi dogru olmak zorundadir.
    """
    np = _numpy_or_none()
    if np is None:
        return {"durum": "atlandi", "neden": "numpy yok"}

    m = n = k = size
    ka, kb, kc = dtype_kind(spec["a_type"]), dtype_kind(spec["b_type"]), dtype_kind(spec["c_type"])
    es_a, es_b, es_c = elem_size(spec["a_type"]), elem_size(spec["b_type"]), elem_size(spec["c_type"])
    na, nb, nc = m * k * es_a, k * n * es_b, m * n * es_c

    pa = pb = pc = None
    try:
        pa = cudart.malloc(na)
        pb = cudart.malloc(nb)
        pc = cudart.malloc(nc)
        host_fill(cudart, pa, na, ka, offset=0)
        host_fill(cudart, pb, nb, kb, offset=1)   # A != B : takas testi icin sart
        cudart.memset(pc, 0, nc)
        cudart.sync()

        if spec["compute"] == CUBLAS_COMPUTE_16F:
            alpha = (ctypes.c_uint16 * 1)(0x3C00)
            beta = (ctypes.c_uint16 * 1)(0x0000)
        else:
            alpha = ctypes.c_float(spec["alpha"])
            beta = ctypes.c_float(spec["beta"])
        ap = ctypes.cast(ctypes.byref(alpha), ctypes.c_void_p)
        bp = ctypes.cast(ctypes.byref(beta), ctypes.c_void_p)

        cublas.set_math(spec["math"])
        code = cublas.gemm_ex(m, n, k, ap, pa, spec["a_type"], m,
                              pb, spec["b_type"], k, bp,
                              pc, spec["c_type"], m,
                              spec["compute"], CUBLAS_GEMM_DEFAULT)
        if code != 0:
            return {"durum": "hata", "neden": f"cublasGemmEx hata kodu {code}"}
        cudart.sync()

        raw = read_back(cudart, pc, nc)
        got = decode_device_buffer(np, raw, spec["c_type"]).reshape(m, n)

        # Referans: deterministik tam sayilar -> float64 matmul.
        # A offset=0, B offset=1 (host_fill ile ayni) -> A != B.
        A = build_host_array(m * k, ka, offset=0)
        B = build_host_array(k * n, kb, offset=1)
        if ka == "bf16":
            A = decode_device_buffer(np, A.tobytes(), CUDA_R_16BF).reshape(m, k)
        else:
            A = A.astype(np.float64).reshape(m, k)
        if kb == "bf16":
            B = decode_device_buffer(np, B.tobytes(), CUDA_R_16BF).reshape(k, n)
        else:
            B = B.astype(np.float64).reshape(k, n)
        # KOLON-MAJOR: cuBLAS bu veriyi devrik gorur -> C_np = B_np @ A_np
        ref = B @ A

        # Tasma kontrolu: inf/nan varsa olcum gecersiz (fp16 cikisli yolda
        # test verisi tasarsa burada yakalanir).
        if not np.isfinite(got).all():
            return {"durum": "BASARISIZ", "neden": "sonuc inf/nan iceriyor (tasma)",
                    "boyut": size}

        abs_err = np.abs(got - ref)
        denom = np.maximum(np.abs(ref), 1.0)
        rel = abs_err / denom
        max_rel = float(rel.max())
        mean_rel = float(rel.mean())
        checksum_got = float(got.sum())
        checksum_ref = float(ref.sum())
        checksum_rel = abs(checksum_got - checksum_ref) / max(abs(checksum_ref), 1.0)

        # Toleranslar: fp32 biriktirme ~1e-5, fp16/bf16 biriktirme daha kaba
        if spec["c_type"] == CUDA_R_32F:
            tol_max, tol_mean, tol_sum = 2e-4, 2e-5, 2e-5
        else:
            tol_max, tol_mean, tol_sum = 2e-2, 2e-3, 2e-3

        checks = {
            "max_rel_hata": round(max_rel, 8),
            "mean_rel_hata": round(mean_rel, 10),
            "checksum_bagil": round(checksum_rel, 10),
            "tolerans_max": tol_max,
            "tolerans_mean": tol_mean,
            "tolerans_checksum": tol_sum,
            "gecti": bool(max_rel <= tol_max and mean_rel <= tol_mean and checksum_rel <= tol_sum),
            "ornek_got": round(float(got[0, 0]), 6),
            "ornek_ref": round(float(ref[0, 0]), 6),
            "boyut": size,
        }
        checks["durum"] = "tamam" if checks["gecti"] else "BASARISIZ"
        return checks
    except Exception as exc:
        return {"durum": "hata", "neden": str(exc)}
    finally:
        cudart.free(pa)
        cudart.free(pb)
        cudart.free(pc)


def elem_size(cuda_type: int) -> int:
    return 4 if cuda_type == CUDA_R_32F else 2


def run_path(cudart: Cudart, cublas: Cublas, nvml: Nvml, name: str,
             spec: dict, size: int, iters: int, warmup: int) -> dict:
    m = n = k = size
    es_a = elem_size(spec["a_type"])
    es_b = elem_size(spec["b_type"])
    es_c = elem_size(spec["c_type"])

    nbytes_a = m * k * es_a
    nbytes_b = k * n * es_b
    nbytes_c = m * n * es_c

    free_before, total = cudart.mem_info()
    need = nbytes_a + nbytes_b + nbytes_c
    if free_before < need * 1.15:
        return {
            "ad": name, "durum": "atlandi",
            "hata": f"yetersiz VRAM: gerekli ~{need/2**20:.0f} MiB, bos {free_before/2**20:.0f} MiB",
        }

    a = b = c = None
    try:
        a = cudart.malloc(nbytes_a)
        b = cudart.malloc(nbytes_b)
        c = cudart.malloc(nbytes_c)

        fill_kind = {CUDA_R_32F: "fp32", CUDA_R_16F: "fp16", CUDA_R_16BF: "bf16"}[spec["a_type"]]
        fill_mode = host_fill(cudart, a, nbytes_a, fill_kind)
        host_fill(cudart, b, nbytes_b, fill_kind)
        cudart.memset(c, 0, nbytes_c)
        cudart.sync()

        # ONEMLI: alpha/beta tipi computeType'a baglidir.
        # CUBLAS_COMPUTE_16F ise cuBLAS bu isaretcileri __half olarak okur.
        # float gonderilirse bit deseni (0x3F800000) half olarak 0.0 okunur,
        # alpha=0 olur ve cuBLAS isi yapmadan doner -> fiziksel olarak imkansiz
        # (ornegin 1400 TFLOPS) sonuclar cikar. Bu hata 2026-10-28'de bulundu.
        if spec["compute"] == CUBLAS_COMPUTE_16F:
            alpha = (ctypes.c_uint16 * 1)(0x3C00)   # half 1.0
            beta = (ctypes.c_uint16 * 1)(0x0000)    # half 0.0
        else:
            alpha = ctypes.c_float(spec["alpha"])
            beta = ctypes.c_float(spec["beta"])
        alpha_ptr = ctypes.cast(ctypes.byref(alpha), ctypes.c_void_p)
        beta_ptr = ctypes.cast(ctypes.byref(beta), ctypes.c_void_p)

        cublas.set_math(spec["math"])

        def once() -> None:
            code = cublas.gemm_ex(
                m, n, k, alpha_ptr, a, spec["a_type"], m,
                b, spec["b_type"], k, beta_ptr,
                c, spec["c_type"], m,
                spec["compute"], CUBLAS_GEMM_DEFAULT,
            )
            if code != 0:
                raise RuntimeError(f"cublasGemmEx hata kodu {code}")

        # isinma
        for _ in range(max(1, warmup)):
            once()
        cudart.sync()

        # SAGLIK KONTROLU (v3): "4 bayt sifir degil" yeterli degildi (QA_V2 P1-2/P2-6).
        # Gercek sayisal dogrulama numeric_verify() ile ayri ve kucuk boyutta yapilir;
        # sonucu main() yollar ve basarisiz yolu olcumden cikarir. Burada yalnizca
        # ucuz bir sifir kontrolu birakilir: tamamen sifir C, hicbir sey
        # hesaplanmadiginin kesin isaretidir.
        probe_raw = read_back(cudart, c, 8)
        if not any(probe_raw[:4]):
            return {
                "ad": name, "durum": "gecersiz",
                "rol": spec["role"], "aciklama": spec["aciklama"],
                "hata": ("GEMM sonucu C tamamen sifir - is gercekte yapilmamis. "
                         "Olcum gecersiz."),
            }

        sampler = Sampler(nvml)
        sampler.start()
        sureler = []
        for _ in range(iters):
            t0 = time.perf_counter()
            once()
            cudart.sync()
            sureler.append(time.perf_counter() - t0)
        sampler.stop()

        flop = 2.0 * m * n * k
        med = statistics.median(sureler)
        tflops_med = flop / med / 1e12
        tflops_max = flop / min(sureler) / 1e12

        return {
            "ad": name,
            "durum": "tamam",
            "aciklama": spec["aciklama"],
            "rol": spec["role"],
            "boyut": size,
            "tur_sayisi": len(sureler),
            "flop": flop,
            "sure_ms": {
                "medyan": round(med * 1000, 3),
                "en_iyi": round(min(sureler) * 1000, 3),
                "en_kotu": round(max(sureler) * 1000, 3),
                "std": round(statistics.pstdev(sureler) * 1000, 3),
            },
            "tflops": {
                "medyan": round(tflops_med, 2),
                "en_iyi": round(tflops_max, 2),
            },
            "vram_mib": round(need / 2**20, 1),
            "doldurma": fill_mode,
            "nvml": sampler.summary(),
        }
    finally:
        cudart.free(a)
        cudart.free(b)
        cudart.free(c)


# ---------------------------------------------------------------------------
# Ortam raporu
# ---------------------------------------------------------------------------
def detect_tf32_support(cudart: "Cudart", cublas: "Cublas") -> dict:
    """
    Gercek TF32 yolunun desteklenip desteklenmedigini AMPIRIK olarak test eder.
    QA_V2 P2-2: v2'de 'tf32' yolu CUBLAS_COMPUTE_32F + TF32 math mode kullaniyordu;
    oysa CUBLAS_COMPUTE_32F_FAST_TF32 sabiti tanimli olmasina ragmen hic
    kullanilmiyordu. cuBLAS 11+ icin dogru yol FAST_TF32 hesaplama tipidir.

    Burada iki varyanti da calistirip sonuclarini karsilastirir:
      - FAST_TF32  (dogru TF32 yolu)
      - COMPUTE_32F + TF32 math mode (v2'nin kullandigi yol)
    Ikisi de gercekten TF32 kullaniyorsa sonuclari birbirine yakin olmali ve
    saf fp32'den farkli olmali.
    """
    np = _numpy_or_none()
    if np is None:
        return {"destekleniyor": None, "neden": "numpy yok, ampirik test yapilamaz"}

    size = 128
    es = 4
    n = size * size * es
    out = {"test_boyutu": size}

    def _run(compute_type, math_mode):
        pa = pb = pc = None
        try:
            pa = cudart.malloc(n)
            pb = cudart.malloc(n)
            pc = cudart.malloc(n)
            # TF32 hassasiyet farkini gormek icin tam sayi yerine kesirli veri
            raw_a = np.linspace(0.5, 1.5, size * size, dtype=np.float32).tobytes()
            raw_b = np.linspace(1.5, 2.5, size * size, dtype=np.float32).tobytes()
            for ptr, raw in ((pa, raw_a), (pb, raw_b)):
                src = ctypes.create_string_buffer(raw, n)
                if cudart.lib.cudaMemcpy(ptr, ctypes.cast(src, ctypes.c_void_p), n, 4) != 0:
                    raise RuntimeError("cudaMemcpy(H2D) basarisiz")
            if cudart.lib.cudaMemset(pc, 0, n) != 0:
                raise RuntimeError("cudaMemset basarisiz")
            cudart.sync()
            alpha = ctypes.c_float(1.0)
            beta = ctypes.c_float(0.0)
            ap = ctypes.cast(ctypes.byref(alpha), ctypes.c_void_p)
            bp = ctypes.cast(ctypes.byref(beta), ctypes.c_void_p)
            cublas.set_math(math_mode)
            code = cublas.gemm_ex(size, size, size, ap, pa, CUDA_R_32F, size,
                                  pb, CUDA_R_32F, size, bp, pc, CUDA_R_32F, size,
                                  compute_type, CUBLAS_GEMM_DEFAULT)
            if code != 0:
                raise RuntimeError(f"cublasGemmEx hata kodu {code}")
            cudart.sync()
            raw = read_back(cudart, pc, n)
            return np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(size, size)
        finally:
            if pa is not None:
                try:
                    cudart.free(pa)
                    cudart.free(pb)
                    cudart.free(pc)
                except Exception:
                    pass

    try:
        a_ref = np.linspace(0.5, 1.5, size * size, dtype=np.float32).astype(np.float64).reshape(size, size)
        b_ref = np.linspace(1.5, 2.5, size * size, dtype=np.float32).astype(np.float64).reshape(size, size)
        # Kolon-major: cuBLAS veriyi devrik gorur -> C_np = B @ A
        exact = b_ref @ a_ref

        fast = _run(CUBLAS_COMPUTE_32F_FAST_TF32, CUBLAS_DEFAULT_MATH)
        legacy = _run(CUBLAS_COMPUTE_32F, CUBLAS_TF32_TENSOR_OP_MATH)

        def rel(x):
            return float(np.abs(x - exact).max() / np.abs(exact).max())

        out["fast_tf32_bagil_hata"] = round(rel(fast), 8)
        out["legacy_mathmode_bagil_hata"] = round(rel(legacy), 8)
        out["fast_ile_legacy_arasindaki_bagil_fark"] = round(
            float(np.abs(fast - legacy).max() / max(np.abs(fast).max(), 1e-9)), 8)
        # TF32 ~10 bit mantis: fp32'ye gore ~1e-3 mertebesinde hata beklenir
        out["fast_tf32_calisiyor"] = out["fast_tf32_bagil_hata"] > 1e-6
        out["legacy_yol_tf32_veriyor"] = out["legacy_mathmode_bagil_hata"] > 1e-6
        out["destekleniyor"] = bool(out["fast_tf32_calisiyor"])
        out["aciklama"] = (
            "fast_tf32_bagil_hata ~1e-3 ise gercek TF32 calisiyor demektir; "
            "0 ise TF32 uygulanmiyor (saf fp32 gibi davraniyor)."
        )
        return out
    except Exception as exc:
        return {"destekleniyor": None, "neden": str(exc)}


def script_provenance() -> dict:
    """
    QA_V2 P2-7: 'provenance: measured' kendinden beyandi. v3, olcumu ureten
    betigin SHA-256'sini ve parametrelerini kayda gecirir; boylece bir JSON'un
    hangi kod surumuyle uretildigi sonradan denetlenebilir.
    """
    import hashlib
    import inspect
    try:
        src = Path(__file__).resolve()
        raw = src.read_bytes()
        return {
            "betik_dosyasi": src.name,
            "betik_sha256": hashlib.sha256(raw).hexdigest(),
            "betik_boyut": len(raw),
            "tool_version": TOOL_VERSION,
        }
    except Exception as exc:
        return {"betik_sha256": None, "hata": str(exc)}


def environment_report(libs: dict, cudart: Cudart | None, cublas: Cublas | None,
                       nvml: Nvml, args) -> dict:
    env = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "machine": platform.machine(),
        "hostname": platform.node() if os.environ.get("SEIKILOS_KEEP_HOSTNAME") else "<redacted>",
        "dlls": {k: v for k, v in libs.items() if k != "search_dirs"},
        "search_dirs_denenen": len(libs.get("search_dirs", [])),
    }
    if cublas is not None:
        env["cublas_version"] = cublas.version()
    if cudart is not None:
        try:
            free, total = cudart.mem_info()
            env["vram_total_mib"] = round(total / 2**20, 0)
            env["vram_bos_mib"] = round(free / 2**20, 0)
            env["cuda_device_sayisi"] = cudart.device_count()
        except Exception as exc:
            env["vram_hata"] = str(exc)
    env["nvml"] = {
        "aktif": bool(nvml and nvml.ok),
        "hata": getattr(nvml, "err_msg", "") if nvml else "yok",
        "gpu_adi": nvml.name() if (nvml and nvml.ok) else None,
    }
    env["nvidia_smi"] = query_nvidia_smi()
    return env


def query_nvidia_smi() -> dict:
    """nvidia-smi varsa kimlik ve guc bilgisini alir; yoksa bos doner."""
    import subprocess
    out = {}
    exe = None
    for cand in ("nvidia-smi", r"C:\Windows\System32\nvidia-smi.exe"):
        try:
            subprocess.run([cand, "--version"], capture_output=True, timeout=15, check=True)
            exe = cand
            break
        except Exception:
            continue
    if not exe:
        out["mevcut"] = False
        return out
    out["mevcut"] = True
    fields = ("name,driver_version,vbios_version,pci.device_id,pci.sub_device_id,"
              "memory.total,power.limit,power.max_limit,temperature.gpu,"
              "pcie.link.gen.current,pcie.link.width.current,clocks.current.sm")
    try:
        r = subprocess.run([exe, "-i", os.environ.get("SEIKILOS_NVML_INDEX", os.environ.get("GPUQA_NVML_INDEX", "0")), f"--query-gpu={fields}", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=20)
        if r.returncode == 0 and r.stdout.strip():
            names = fields.split(",")
            vals = [v.strip() for v in r.stdout.strip().split(",")]
            out["gpu"] = {n: (vals[i] if i < len(vals) else None) for i, n in enumerate(names)}
    except Exception as exc:
        out["hata"] = str(exc)
    return out


def gpu_busy_warning(nvml: Nvml) -> str | None:
    """GPU baska bir is tarafindan kullaniliyorsa uyarir."""
    if not (nvml and nvml.ok):
        return None
    util = nvml.util_gpu()
    temp = nvml.temp_c()
    if util is not None and util > 15:
        return f"GPU kullanim orani %{util} - baska bir uygulama calisiyor olabilir. Olcumler dusuk cikabilir."
    if temp is not None and temp > 70:
        return (f"GPU sicakligi {temp} C - kart termal throttle sinirina yakin olabilir. "
                "Olcumu serin bir kartla tekrarlayin.")
    return None


# ---------------------------------------------------------------------------
# Ana akis
# ---------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(
        description="RTX3060 GPU Unlock Lab - stok (kilitli) performans olcumu",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("--size", type=int, default=4096, help="GEMM kenar boyutu (varsayilan 4096)")
    ap.add_argument("--iters", type=int, default=30, help="olcum turu (varsayilan 30)")
    ap.add_argument("--warmup", type=int, default=5, help="isinma turu (varsayilan 5)")
    ap.add_argument("--paths", nargs="+", choices=ALL_PATHS, default=None,
                    help=f"olculecek yollar (varsayilan: {' '.join(DEFAULT_PATHS)})")
    ap.add_argument("--quick", action="store_true", help="2048^3, 10 tur")
    ap.add_argument("--label", default="stok", help="sonuc dosyasi etiketi")
    ap.add_argument("--out-dir", default=None, help="sonuc klasoru (varsayilan: ./results)")
    ap.add_argument("--dll-dir", default=None, help="cuBLAS/cuDART DLL klasoru")
    ap.add_argument("--list-dlls", action="store_true", help="sadece DLL kesfini yazdir")
    ap.add_argument("--check", action="store_true", help="GPU'ya dokunmadan ortam kontrolu")
    args = ap.parse_args()

    if args.quick:
        # QA_V2 P2-9: sessiz dusurmeyi kaldir - kullaniciya acikca soyle
        if args.size > 2048 or args.iters > 10:
            print()
            print(f" [BILGI] --quick etkin: boyut {args.size}->2048, tur {args.iters}->10 "
                  "olarak dusuruldu.")
            print("         Tam olcum icin --quick kullanmayin.")
        args.size = min(args.size, 2048)
        args.iters = min(args.iters, 10)

    paths = args.paths or DEFAULT_PATHS

    print("=" * 68)
    print(" RTX3060 GPU UNLOCK LAB - STOK PERFORMANS OLCUMU (benchmark_baseline)")
    print("=" * 68)
    print(f" surum      : {TOOL_VERSION}")
    print(f" boyut      : {args.size}^3   tur: {args.iters}   isinma: {args.warmup}")
    print(f" yollar     : {', '.join(paths)}")
    print("-" * 68)

    libs = discover_libraries(args.dll_dir)

    if args.list_dlls:
        print(" Aranan klasorler:")
        for d in libs["search_dirs"]:
            print(f"   - {d}")
        print(" Bulunanlar:")
        for k in ("cudart", "cublas", "cublasLt", "nvml"):
            print(f"   {k:9s}: {libs[k] or 'BULUNAMADI'}")
        return 0 if (libs["cudart"] and libs["cublas"]) else 3

    eksik = [k for k in ("cudart", "cublas") if not libs[k]]
    if eksik:
        print()
        print(" [HATA] Gerekli CUDA kutuphaneleri bulunamadi: " + ", ".join(eksik))
        print(" Cozumler:")
        print("   1) Ollama kurulu ise genelde vardir:")
        print(r"      %LOCALAPPDATA%\Programs\Ollama\lib\ollama\cuda_v13")
        print("   2) --dll-dir ile klasoru elle verin.")
        print("   3) CUDA Toolkit kurun (cuBLAS icerir).")
        print("   NOT: bu betik hicbir sey indirmez ve kurmaz.")
        return 3

    cudart = cublas = None
    nvml = Nvml(libs["nvml"])
    try:
        cudart = Cudart(libs["cudart"])
        ndev = cudart.device_count()
        if ndev < 1:
            print(" [HATA] CUDA aygiti bulunamadi.")
            return 4
        # QA_V2 P2-3: cudaSetDevice hic cagrilmiyordu. Tek GPU'da sorun degil
        # ama cok GPU'lu sistemde yanlis cihaz olculur.
        if ndev > 1:
            print(f" [UYARI] {ndev} CUDA aygiti bulundu. Olcum aygit 0 uzerinde yapilir; "
                  "baska aygit secmek icin CUDA_VISIBLE_DEVICES kullanin.")
        setdev_rc = cudart.lib.cudaSetDevice(0)
        if setdev_rc != 0:
            print(f" [HATA] cudaSetDevice(0) basarisiz, cudaError {setdev_rc}")
            return 4
        cublas = Cublas(libs["cublas"])
        cudart.sync()

        env = environment_report(libs, cudart, cublas, nvml, args)

        if args.check:
            print(" ORTAM KONTROLU (GPU'ya yuk bindirilmedi)")
            print(json.dumps(env, indent=2, ensure_ascii=False))
            return 0

        gpu_name = (env.get("nvml") or {}).get("gpu_adi") or "bilinmiyor"
        print(f" GPU        : {gpu_name}")
        print(f" cuBLAS     : {env.get('cublas_version')}")
        print(f" VRAM       : {env.get('vram_total_mib')} MiB (bos {env.get('vram_bos_mib')} MiB)")
        print(f" NVML       : {'aktif' if env['nvml']['aktif'] else 'kapali - guc/sicaklik orneklenemeyecek'}")
        warn = gpu_busy_warning(nvml)
        if warn:
            print()
            print(" [UYARI] " + warn)
        print("-" * 68)

        # --- TF32 yetenegini ampirik olarak belirle (QA_V2 P2-2) ---
        tf32_info = detect_tf32_support(cudart, cublas)
        print(f" TF32       : " + ("gercek TF32 calisiyor"
              if tf32_info.get("destekleniyor") else
              "DESTEKLENMIYOR - 'tf32' yolu olcumden cikarilir"))
        print("-" * 68)

        # TF32 desteklenmiyorsa o yolu listeden dusur ve nedenini kaydet
        tf32_destek = tf32_info.get("destekleniyor")
        etkin_yollar = []
        cikarilan = []
        for nm in paths:
            if nm == "tf32" and tf32_destek is not True:
                cikarilan.append({
                    "ad": "tf32", "durum": "desteklenmiyor",
                    "rol": PATHS["tf32"]["role"],
                    "aciklama": PATHS["tf32"]["aciklama"],
                    "hata": ("TF32 hesaplama yolu bu sistemde dogrulanamadi; "
                             "olcum yapilmadi."),
                    "tf32_testi": tf32_info,
                })
                continue
            etkin_yollar.append(nm)

        sonuclar = list(cikarilan)
        for name in etkin_yollar:
            spec = PATHS[name]
            print(f" {name:14s} dogrulaniyor...", end="", flush=True)
            # --- SAYISAL DOGRULAMA (QA_V2 P1-2 / P2-6) ---
            try:
                nv = numeric_verify(cudart, cublas, spec, size=256)
            except Exception as exc:
                nv = {"durum": "hata", "neden": str(exc)}

            if nv.get("durum") != "tamam":
                print(f"\r {name:14s} GECERSIZ: sayisal dogrulama basarisiz -> {nv.get('neden') or nv.get('durum')}")
                sonuclar.append({
                    "ad": name, "durum": "gecersiz", "rol": spec["role"],
                    "aciklama": spec["aciklama"],
                    "hata": "sayisal dogrulama basarisiz; olcum gecersiz sayildi",
                    "sayisal_dogrulama": nv,
                })
                continue
            print(f"\r {name:14s} dogrulandi (max_rel={nv['max_rel_hata']:.2e})   ", end="", flush=True)

            try:
                r = run_path(cudart, cublas, nvml, name, spec, args.size, args.iters, args.warmup)
            except Exception as exc:
                r = {"ad": name, "durum": "hata", "hata": str(exc), "rol": spec["role"]}
            r["sayisal_dogrulama"] = nv
            sonuclar.append(r)
            if r.get("durum") == "tamam":
                print(f"\r {name:14s} {r['tflops']['medyan']:8.2f} TFLOPS  "
                      f"(medyan {r['sure_ms']['medyan']:.2f} ms, dogrulama OK)")
            else:
                print(f"\r {name:14s} ATLANDI/HATA: {r.get('hata')}")

        print("-" * 68)

        dogrulanan = [r["ad"] for r in sonuclar
                      if r.get("sayisal_dogrulama", {}).get("durum") == "tamam"]
        payload = {
            "provenance": "measured",
            "provenance_note": ("Bu dosya bu makinede GERCEK olarak calistirilmis bir olcumdur. "
                                "Ornek/simule veri degildir."),
            # QA_V2 P2-7: kendinden beyan yerine denetlenebilir kimlik
            "provenance_detail": script_provenance(),
            "tool": "benchmark_baseline.py",
            "tool_version": TOOL_VERSION,
            "lab": "RTX3060 GPU Unlock Lab",
            "label": args.label,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "timestamp_local": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "state": {
                "aciklama": "Olcum anindaki GPU durumu. 'stok' = unlock uygulanmamis.",
                "etiket": args.label,
            },
            "protocol": {
                "gemm": "cuBLAS cublasGemmEx, opA=opB=N, kare matris",
                "size": args.size,
                "iters": args.iters,
                "warmup": args.warmup,
                "flop_formul": "2*m*n*k",
                "istatistik": "medyan (aykiri degerlere dayanikli)",
                "zamanlama": "time.perf_counter + cudaDeviceSynchronize (olay tabanli degil)",
                "test_verisi": "deterministik tam sayi 1..7 (fp16/bf16/fp32'de birebir)",
                "sayisal_dogrulama": {
                    "yontem": "256^3 GEMM sonucu numpy float64 referansiyla karsilastirildi",
                    "tolerans_fp32_out": {"max_rel": 2e-4, "mean_rel": 2e-5, "checksum": 2e-5},
                    "tolerans_dusuk_hassasiyet_out": {"max_rel": 2e-2, "mean_rel": 2e-3, "checksum": 2e-3},
                    "dogrulanan_yollar": dogrulanan,
                },
            },
            "tf32_testi": tf32_info,
            "environment": env,
            "results": sonuclar,
            "uyarilar": [w for w in [warn] if w],
        }

        out_dir = Path(args.out_dir) if args.out_dir else Path(__file__).resolve().parent / "results"
        out_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        safe_label = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in args.label)
        out_path = out_dir / f"benchmark_baseline_{safe_label}_{stamp}.json"
        out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

        print()
        print(" Ozet (medyan TFLOPS):")
        for r in sonuclar:
            if r.get("durum") == "tamam":
                rol = "ASIL YOL" if r.get("rol") == "primary" else "KONTROL "
                print(f"   {r['ad']:14s} {rol}  {r['tflops']['medyan']:8.2f}")
        print()
        print(f" JSON yazildi: {out_path}")
        print()
        print(" Sirada: ayni komutu unlock sonrasi tekrar calistirin ve iki JSON'u")
        print("         benchmark_compare.py ile karsilastirin.")
        return 0

    except RuntimeError as exc:
        print()
        print(f" [HATA] {exc}")
        return 5
    finally:
        if cublas is not None:
            cublas.close()


if __name__ == "__main__":
    sys.exit(main())
