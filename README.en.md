<!-- seikilos · Threnos Games -->
```
ᛊ ᛖ ᛁ ᚲ ᛁ ᛚ ᛟ ᛊ   ░▒▓  s e i k i l o s  ▓▒░   Threnos Games
ᚠ ᚨ ᛁ ᚾ ░ 1 0 1 1 ░ ᚺ ᛟ ᛊ ᛟ ░ ⚡ ♨ ≋ ◴ ▓ ⟁ ↺ ⌬ ░ ᚢ ᚡ ░ 0 1 1 0 ░ ᛗ
░ ᛞ ░ ᚲ ░ 0 ░ ᛁ ░ ⟁ ░ 1 ░ ᚨ ░ ◴ ░ ᛏ ░ 0 ░ ≋ ░ ᛒ ░ 1 ░ ♨ ░ ᚷ ░ 0 ░ ⚡
```

# ᛊᛖᛁᚲᛁᛚᛟᛊ ░ seikilos

**Threnos Games** · two-node GPU unlock, tuning and evidence repository

**ᛚ Language:** [Türkçe](README.md) · English (this page) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md)

> Formerly `gpuqa`; the old URL redirects here. The Turkish [README.md](README.md) is the full reference.

## ⌬ Symbol map

| Symbol | Meaning |
|:---:|---|
| ᛊᛖᛁᚲᛁᛚᛟᛊ | repository: seikilos |
| ᚠᚨᛁᚾᛟᚢ | node **phainou** (RTX 3090) |
| ᚺᛟᛊᛟᚾ | node **hoson** (RTX 3060) |
| ᚢ | Tensor unlock |
| ᚢᚡ | undervolt |
| ⚡ | power limit / draw (W) |
| ♨ | temperature (°C) |
| ≋ | fan |
| ◴ | core clock (MHz) |
| ▓ | load (FurMark, game, GEMM) |
| ⟁ | V/F curve, control path |
| ↺ | rollback |
| ⌬ | measurement / evidence |
| ✓ | verified |
| ⊘ | not included |
| ⚠ | warning |
| § | license / liability |

## ᛗ Nodes

| Code | Rune | Card | Slot |
|---|---|---|---|
| `phainou` | ᚠᚨᛁᚾᛟᚢ | Zotac NVIDIA GeForce RTX 3090 Trinity (GA102, 24 GB) | PCIe 3.0 x16 |
| `hoson` | ᚺᛟᛊᛟᚾ | MSI NVIDIA GeForce RTX 3060 (GA106, 12 GB) | PCIe 3.0 x4 (chipset) |

Naming rule: `<node>-<task>-v<version>`, lower case with hyphens, e.g. `phainou-uv-v2`.

### ᛊ Origin

The **Seikilos epitaph** is a tombstone found near Tralles (today Aydın, Türkiye). It carries the
oldest complete surviving song together with its musical notation (c. 1st century AD). Its first
line is **Ὅσον ζῇς, φαίνου** (*hoson zēs, phainou*), "while you live, shine". The node names come
from that line: **phainou** ("shine") is the large node, **hoson** ("while") the small one.

## ᚢ Tensor unlock (`unlock/`)

On Ampere cards (GA102, GA106), Tensor paths with FP16/BF16/TF32 inputs and **FP32 accumulation**
are limited to half rate at the factory. The open-source **nv-uefi-unlocker** (GPL-2.0) removes this
limit at boot, before Windows starts, with a UEFI application. This repository does **not** contain
that tool. It contains the method, the measurement tools and the evidence from Threnos Games'
two-card setup.

| ᛊ | ᚠᚨᛁᚾᛟᚢ phainou · RTX 3090 | ᚺᛟᛊᛟᚾ hoson · RTX 3060 |
|---|---|---|
| ⌬ Chip | GA102 | GA106 |
| ᚢ Tool version | nv-uefi-unlocker v2.2.1 | v2.1.11 (October), v2.2.1 (two cards, December) |
| ▓ fp16_fp32acc | 69.42 → 118.79 TF (×1.71) | 25.83 → 44.81 TF (×1.73) |
| ▓ bf16_fp32acc | 69.35 → 129.48 TF (×1.87) | 25.57 → 49.37 TF (×1.93) |
| ▓ tf32 | 33.79 → 65.31 TF (×1.93) | 12.26 → 25.08 TF (×2.05) |
| ⟁ Control paths | ×0.99 / ×1.06 (flat) | ×1.01 / ×1.02 (flat) |
| ✓ Verdict | discriminative: YES | discriminative: YES |

**How it was done (summary):**
1. ⌬ `unlock/tools/DONANIM_KONTROLU.cmd` writes a read-only hardware report (Secure Boot, BitLocker, GPU identity).
2. ▓ `unlock/tools/benchmark_baseline.py` takes a **stock** GEMM measurement (cuBLAS, 4096³, 300 iterations).
3. ᚢ The official nv-uefi-unlocker release is put on a USB stick as its own documentation describes. At boot the card is confirmed from the USB stick, then Windows starts.
4. ▓ The same script runs again with the same protocol. For two cards, use `unlock/tools/iki-kart-olcum.ps1`.
5. ✓ `python -m seikilos compare` compares the stock and unlocked runs. If the control paths do not stay flat, the result is rejected.

**Know before you try:**
- ↺ **It is not persistent.** Nothing is written to the VBIOS or flash. It must be done again on every cold boot. Booting without the USB stick, or sleep (S3), returns the card to stock. To roll back: power off, power on.
- ⚠ The gain appears **only in FP32-accumulate Tensor work** (some AI and compute loads). Games gain **nothing**.
- ⚠ One attempt to automate the boot without USB ended in a `VIDEO_TDR_FAILURE (0x116)` crash. The recommended path is **manual boot from USB**.
- ⊘ This repository does **not** contain NVIDIA firmware files, unlocker binaries or machine-specific boot backups, and never will. Download tools only from the official source.
- § You apply it at your own risk. Check your card maker's warranty terms.

## ᚢᚡ Tuning profiles (`tuning/`)

| Profile | Node | ⟁ Curve | ⚡ Power | ≋ Fan |
|---|---|---|---|---|
| `phainou-uv-v2` | ᚠᚨᛁᚾᛟᚢ | stock curve +105 MHz, **1800 MHz from 875 mV** | 91 % = 318.5 W | untouched (FanControl) |
| `hoson-uv-v1` | ᚺᛟᛊᛟᚾ | stock curve +100 MHz, 1800 MHz cap (~950 mV) | 88 % = 149.6 W | untouched (FanControl) |

- `tuning/profiles/*.cfg`: MSI Afterburner `[Profile4]` sections. Fan fields are empty, so Afterburner never touches the fans.
- `tuning/profiles/*_vf.csv`: the same curve in readable form.
- `tuning/scripts/`: profile generator, `uygula.ps1` (apply, takes a backup first) and `geri_al.ps1` (↺ rollback).

⌬ Measurements, 14 Dec 2026 (FurMark 2 Vulkan and in-game GTA, averages of the last 60 s under load):

| Node | Setting | ▓ Load | ♨ max | ⚡ W | ◴ MHz | FPS |
|---|---|---|---:|---:|---:|---:|
| ᚠᚨᛁᚾᛟᚢ | stock 350 W | FurMark | 75 | 349 | 1535 | 202 |
| ᚠᚨᛁᚾᛟᚢ | **phainou-uv-v2** | FurMark | 69 | 319 | 1409 | **197** |
| ᚠᚨᛁᚾᛟᚢ | **phainou-uv-v2** | GTA, 5 min | 54 | 193 | 1785 | — |
| ᚺᛟᛊᛟᚾ | curve 170 W | FurMark | 64 | 170 | 1594 | 117 |
| ᚺᛟᛊᛟᚾ | **hoson-uv-v1** | FurMark | 57 | 150 | 1501 | **111** |

phainou: −2.5 % FPS for −30 W and −5 °C. hoson: −5 % FPS for −20 W and −7 °C. Raw logs are in `tuning/measurements/raw/`.
⚠ Every card is different: check stability and temperature on your own hardware first.

## ⌬ GEMM evidence auditor (`seikilos` Python package)

`seikilos` never measures and never touches hardware. It reads benchmark JSON files and checks
three things: the arithmetic (TFLOPS = FLOP / time), physical plausibility, and whether the
control paths stayed flat. Standard library only, Python 3.9+.

    python -m seikilos validate  fixtures/stock.json
    python -m seikilos recompute fixtures/unlocked.json
    python -m seikilos compare   --stok fixtures/stock.json --unlock fixtures/unlocked.json
    python -m unittest discover -s tests

See the English section at the end of [README.md](README.md) for all options.

## § License

MIT, see [LICENSE](LICENSE). nv-uefi-unlocker is a separate project under GPL-2.0 and is not part of this repository.

---
**Threnos Games** · ᛊᛖᛁᚲᛁᛚᛟᛊ · github.com/threnosgames/seikilos
