<!-- seikilos · Threnos Games -->
```
ᛊ ᛖ ᛁ ᚲ ᛁ ᛚ ᛟ ᛊ   ░▒▓  s e i k i l o s  ▓▒░   Threnos Games
ᚠ ᚨ ᛁ ᚾ ░ 1 0 1 1 ░ ᚺ ᛟ ᛊ ᛟ ░ ⚡ ♨ ≋ ◴ ▓ ⟁ ↺ ⌬ ░ ᚢ ᚡ ░ 0 1 1 0 ░ ᛗ
░ ᛞ ░ ᚲ ░ 0 ░ ᛁ ░ ⟁ ░ 1 ░ ᚨ ░ ◴ ░ ᛏ ░ 0 ░ ≋ ░ ᛒ ░ 1 ░ ♨ ░ ᚷ ░ 0 ░ ⚡
```

# ᛊᛖᛁᚲᛁᛚᛟᛊ ░ seikilos

**Threnos Games** · GPU ölçüm ve kanıt denetimi · *GPU measurement and evidence audit*

[![ci](https://github.com/threnosgames/seikilos-gpu-bench/actions/workflows/ci.yml/badge.svg)](https://github.com/threnosgames/seikilos-gpu-bench/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%20%7C%203.11%20%7C%203.12-blue)](pyproject.toml)

> Eski adı `gpuqa`. Eski adres buraya yönlenir. · *Formerly `gpuqa`; the old URL redirects here.*

**ᛚ Dil · Language · 语言 · Язык:** Türkçe (bu sayfa) · [English](README.en.md) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md)

## ⌬ Sembol haritası · Symbol map

| Sembol | Anlam | Meaning |
|:---:|---|---|
| ᛊᛖᛁᚲᛁᛚᛟᛊ | depo: seikilos-gpu-bench | repository |
| ᚠᚨᛁᚾᛟᚢ | düğüm **phainou** | node **phainou** |
| ᚺᛟᛊᛟᚾ | düğüm **hoson** | node **hoson** |
| ᚢᚡ | undervolt (uv) | undervolt (uv) |
| ⚡ | güç sınırı / çekilen güç (W) | power limit / draw (W) |
| ♨ | sıcaklık (°C) | temperature (°C) |
| ≋ | fan | fan |
| ◴ | çekirdek saati (MHz) | core clock (MHz) |
| ▓ | yük (FurMark, oyun, GEMM) | load (FurMark, game, GEMM) |
| ⟁ | V/F eğrisi | V/F curve |
| ↺ | geri alma | rollback |
| ᚢ | kilit açma (unlock) | unlock |
| ᛊ | özellik | property |
| ᛚ | dil | language |
| ✓ | doğrulandı | verified |
| ⊘ | içermez | not included |
| ⚠ | uyarı | warning |
| § | lisans / sorumluluk | license / liability |
| ⌬ | ölçüm / kanıt | measurement / evidence |

## ᛗ Düğümler · Nodes

| Kod | Rün | Kart (düz yazı) | Yuva | Not |
|---|---|---|---|---|
| `phainou` | ᚠᚨᛁᚾᛟᚢ | Zotac NVIDIA GeForce RTX 3090 Trinity (GA102, 24 GB) | PCIe 3.0 x16 | büyük düğüm · *large node* |
| `hoson` | ᚺᛟᛊᛟᚾ | MSI NVIDIA GeForce RTX 3060 (GA106, 12 GB) | PCIe 3.0 x4 (yonga seti) | küçük düğüm · *small node* |

Adlandırma kuralı · *Naming rule:* `<düğüm>-<iş>-v<sürüm>`, hep küçük harf ve tire.
Örnek: `phainou-uv-v2`. Rünle: `ᚠᚨᛁᚾᛟᚢ·ᚢᚡ·ᛁᛁ` (sürüm, çizgi sayısıyla).

## ᛟ Adın anlamı · Name meaning

Üç depo da adını **Seikilos Yazıtı**'ndan alır. Bu mezar taşı Aydın'da, antik Tralleis yakınında bulundu. Üzerinde, notalarıyla birlikte günümüze tam olarak ulaşmış en eski şarkı yazılıdır (yaklaşık MS 1. yüzyıl). Şarkının ilk dizesi **Ὅσον ζῇς, φαίνου** (*hoson zēs, phainou*): "yaşadıkça parla".

| Depo | Sözcük | Anlamı | İçerik |
|---|---|---|---|
| **seikilos-gpu-bench** ← | Seikilos | taşı yazdıran kişinin adı | GPU ölçüm ve kanıt denetimi araçları |
| [phainou-rtx3090-unlock](https://github.com/threnosgames/phainou-rtx3090-unlock) | φαίνου · phainou | "parla" | RTX 3090, güçlü kart |
| [hoson-rtx3060-unlock](https://github.com/threnosgames/hoson-rtx3060-unlock) | ὅσον · hoson | "yaşadıkça, süresince" | RTX 3060 |

Ad bir kayıt düzenini anlatır: ölçülen, yazıya geçen ve kalan.

## ᛗ Düğüm depoları · Node repositories

Her kartın kilit açma sonuçları, undervolt profili ve ölçümleri kendi deposunda durur.
Bu depo onların ortak denetim aracını ve ölçüm betiklerini taşır.

| Depo | Kart | ᚢ Kilit açma (asıl yollar) | ᚢᚡ Profil |
|---|---|---|---|
| [ᚠᚨᛁᚾᛟᚢ phainou](https://github.com/threnosgames/phainou-rtx3090-unlock) | RTX 3090 (GA102) | ×1,71–1,93, kontroller düz | `phainou-uv-v2` · 318,5 W |
| [ᚺᛟᛊᛟᚾ hoson](https://github.com/threnosgames/hoson-rtx3060-unlock) | RTX 3060 (GA106) | ×1,63–1,80 (TF32: eşleşen stok yok), kontroller düz | `hoson-uv-v1` · 149,6 W |

## ⚙ Ortak araçlar · Shared tools (`tools/`)

| Dosya | Ne yapar |
|---|---|
| `tools/measure/DONANIM_KONTROLU.cmd`, `gpu_inventory.ps1` | ⌬ Salt-okunur donanım raporu (Secure Boot, BitLocker, GPU kimliği). Seri numaraları maskelenir. |
| `tools/measure/benchmark_baseline.py` | ▓ cuBLAS GEMM ölçümü (5 yol, NVML telemetrisi). `SEIKILOS_NVML_INDEX` ile kart seçilir. Bilgisayar adı varsayılan olarak yazılmaz. |
| `tools/measure/iki-kart-olcum.ps1` | ▓ İki kartı sırayla ölçer, her JSON'u `seikilos validate --strict` ile denetler. |
| `tools/tuning/afterburner_profil.py` | ⟁ Kartın kendi stok eğrisinden MSI Afterburner `[Profile4]` üretir. |
| `tools/tuning/uygula.ps1`, `geri_al.ps1` | ᚢᚡ Profili yedek alarak uygular, ↺ yedekten geri alır (yönetici). |
| `tools/make-fixtures.js` | ⌬ Ölçüm JSON'larından kişisel alanları temizleyip fixture üretir. |

⊘ Bu depoda NVIDIA firmware dosyaları, nv-uefi-unlocker (GPL-2.0) ikili dosyaları ve makineye özel açılış yedekleri yoktur.

---

# ⌬ GEMM kanıt denetçisi · GEMM evidence auditor (`seikilos` Python paketi)

## ▓ Neden var

Bir hızlanma iddiasını doğrulamak için üç şey gerekir:

1. **Aritmetik doğru mu?** TFLOPS = FLOP / süre. Bu hesap dosyada yanlış yazılmış olabilir.
2. **Değer fiziksel olarak mümkün mü?** Bir RTX 3060 ~51 TFLOPS Tensor tepesine sahiptir;
   dosyada 1396 TFLOPS yazıyorsa o ölçüm bozuktur ve sessizce yayına girebilir.
3. **Etki ayırt edici mi?** Gerçek bir unlock yalnız FP32-biriktirmeli Tensor yollarını
   hızlandırır; **kontrol yolları düz kalmalıdır**. Saat artışı veya ölçüm gürültüsü ise
   beş yolu birlikte kaydırır. Kontroller düz kalmıyorsa iddia zayıftır.

seikilos bu üç kontrolü otomatikleştirir ve her sayıyı hangi dosyadan aldığını gösterir.

## ⚙ Kurulum

    python -m pip install -e .

Python 3.9+ yeterli. Harici paket gerekmez.

## ▓ Kullanım

### 1. Bir ölçüm dosyasını denetle

    python -m seikilos validate fixtures/stock.json

Temiz dosya için çıkış kodu **0**, sorun bulursa **1**. Aritmetik uyuşmazlığı, fiziksel olarak
imkânsız TFLOPS ve zayıf NVML örneklemesi ayrı ayrı raporlanır.

### 2. TFLOPS'u sıfırdan hesapla

    python -m seikilos recompute fixtures/unlocked.json

    yol               rol              ms   JSON TF  yeniden TF     fark
    fp16_fp32acc      primary       3.067     44.81       44.81   +0.002
    fp16_fp16acc      control       2.829     48.58       48.58   +0.002

### 3. Stok ve unlock koşumlarını karşılaştır

    python -m seikilos compare --stok fixtures/stock.json --unlock fixtures/unlocked.json

Markdown rapor üretir: yol bazında oranlar, kontrol gruplarının durumu, "ayırt edici mi"
hükmü ve uyaranlar (ortam farkı, farklı boot vb.).

Birden fazla unlock koşumu verilebilir:

    python -m seikilos compare --stok fixtures/stock.json --unlock fixtures/unlocked.json --unlock fixtures/unlocked.json

JSON çıktısı için: `--json-out sonuc.json`

## ⟁ Kontrol grubu mantığı

| Yol türü | Örnek | Unlock'tan beklenen |
|---|---|---|
| `primary` (FP32 biriktirmeli) | fp16_fp32acc, bf16_fp32acc, tf32 | **belirgin artış** |
| `control` | fp16_fp16acc, fp32 | **düz kalmalı** |

`discriminates()` fonksiyonu şu hükmü verir: *tüm primary yolları en az 1.3× yükselmiş VE
tüm kontrol yolları ±%10 içinde düz kalmış*. Aksi halde "ayırt edici değil" der.

Bu, "GPU saatim arttı" veya "ölçüm gürültüsü" açıklamalarını dışlar.

## ⌬ JSON şeması

`schema/benchmark.schema.json` (JSON Schema 2020-12). Zorunlu üst düzey alanlar:
`provenance`, `tool`, `tool_version`, `label`, `timestamp`, `protocol`, `results`.

Her `results[]` kaydı: `ad`, `rol` (`primary`/`control`), `flop`, `sure_ms.medyan`,
`tflops.medyan`.

`provenance` alanı `measured` / `fixture` / `simulated` olabilir. **Gerçek raporlarda yalnız
`measured` kabul edilmelidir.**

## ⌬ Fixture'lar

| Dosya | İçerik |
|---|---|
| `fixtures/stock.json` | RTX 3060, unlock öncesi gerçek ölçüm (5 yol) |
| `fixtures/unlocked.json` | Aynı makine, unlock sonrası gerçek ölçüm (5 yol) |
| `fixtures/corrupt_impossible.json` | **Kasıtlı bozuk**: 1396 TFLOPS. Negatif test için |
| `fixtures/phainou/stock.json` | RTX 3090, unlock öncesi gerçek ölçüm (300 tur) |
| `fixtures/phainou/unlocked-set2.json`, `unlocked-set3.json` | Aynı makine, unlock sonrası iki gerçek ölçüm (300 tur) |
| `fixtures/phainou/unlocked-twocard.json` | 3090, ikinci kart takılıyken, unlock sonrası (300 tur) |
| `fixtures/hoson-ikikart/unlocked.json` | 3060, ikinci kart olarak (x4), unlock sonrası (300 tur) |

Fixture'lar gerçek ölçümlerdir; hostname ve yerel DLL yolları temizlenmiştir.
Üretici betik: `tools/make-fixtures.js`.

Bu örnekte stok koşumu 300, unlock koşumu 30 iterasyon kullanır. Araç protokol
farkını bildirir. Eş protokollü yeniden hesaplamada FP16/FP32acc 1,63× ve
BF16/FP32acc 1,80× bulundu. TF32 için eş protokollü stok ölçümü eksik.
[Özgün ölçümler ve takip kaydı](https://github.com/physicsdolphin/nv-uefi-unlocker/issues/238).

| Yol | Stok | Unlock | Oran |
|---|---:|---:|---|
| fp16_fp32acc | 25.83 | 44.81 | ×1.735 |
| bf16_fp32acc | 25.57 | 49.37 | ×1.931 |
| tf32 | 12.26 | 25.08 | ×2.045 |
| fp16_fp16acc (kontrol) | 47.89 | 48.58 | ×1.014 |
| fp32 (kontrol) | 7.85 | 8.00 | ×1.019 |

## ᚠᚨᛁᚾᛟᚢ İkinci örnek: phainou · RTX 3090 (GA102) — 8 Aralık 2026

Zotac RTX 3090 Trinity · ASUS TUF B360-PRO GAMING (BIOS 3101) · i7-9700KF · PCIe 3.0 x16 ·
sürücü 610.88 · VBIOS 94.02.42.80.1f · güç sınırı 350 W · nv-uefi-unlocker v2.2.1.
Stok ve unlock aynı betik, aynı protokol: 4096³, **300 tur**, 5 ısınma. Bu kez protokol eşit.

    python -m seikilos validate --strict --max-tflops 285 fixtures/phainou/*.json
    python -m seikilos compare --stok fixtures/phainou/stock.json \
        --unlock fixtures/phainou/unlocked-set2.json --unlock fixtures/phainou/unlocked-set3.json

| Yol | Stok | Unlock (set 2 / set 3) | Oran |
|---|---:|---:|---|
| fp16_fp32acc | 69.42 | 118.79 / 116.20 | ×1.674–1.711 |
| bf16_fp32acc | 69.35 | 129.48 / 130.26 | ×1.866–1.879 |
| tf32 | 33.79 | 65.31 / 65.33 | ×1.932–1.933 |
| fp16_fp16acc (kontrol) | 133.13 | 131.96 / 131.95 | ×0.990 |
| fp32 (kontrol) | 23.59 | 25.08 / 25.07 | ×1.063 |

Hüküm: **ayırt edici: EVET**, iki kontrol yolu da ±%10 içinde düz.

Notlar (gizlenmeden):

- **`--max-tflops 285` gerekli.** 3090'ın FP16 biriktirmeli kontrol yolu stokta zaten ~133 TF;
  varsayılan 100 TF eşiği 3060 için seçildi ve bu kartta yanlış alarm verir.
- **İlk set (açılıştan 55 sn sonra) ayırt edici çıkmadı.** Kart soğuk başladı: kontrol yolu
  ~1740 MHz'de ×0,87–0,90 düştü. Set 2'de saat 1950–1980 MHz'e döndü ve kontrol yolu düzeldi.
  Ham set 1 depoda değil; ölçüm notu bu yüzden "açılıştan ~2 dk sonra ölç" der.
- Set 3 açılıştan ~11 dk sonra: aynı oranlar. Sürücü kilidi geri getirmedi.
- Bu anakart (ASUS TUF B360-PRO GAMING) için bilinen ilk kayıt: siyah ekran ya da donma olmadı.
- Hız güç tavanında sınırlı: en çok ~282 W ölçüldü, sınır 350 W.

### ᚠᚨᛁᚾᛟᚢ + ᚺᛟᛊᛟᚾ İki kart birlikte: phainou (RTX 3090) + hoson (RTX 3060) — 9 Aralık 2026

Aynı makineye ikinci kart olarak MSI RTX 3060 (GA106) takıldı: PCIe 3.0 x4, ayrı PSU.
`tx-select-bdf.txt` işareti olmadan v2.2.1 iki kartı tek açılışta sırayla işledi. Açılış kaydı:

| Kart | Varlık ailesi | Seçici sonucu | Sonuç |
|---|---|---|---|
| 10de:2204 RTX 3090 @01:00.0 | ga102 | SS0=0x88888888 SS1=0x8 | transaction complete |
| 10de:2504 RTX 3060 @03:00.0 | ga102 | SS0=0x88888888 SS1=0x8 | transaction complete |

"multi-GPU pass complete (2 target(s): 2 attempted, 0 skipped)". GA106 kartı da `ga102`
adlı aynı varlık dosyalarıyla işleniyor; "ga102 dosyaları yalnız 3090 içindir" varsayımı yanlıştır.

Aynı açılışta iki kart da ölçüldü (300 tur). Kart `CUDA_DEVICE_ORDER=PCI_BUS_ID` +
`CUDA_VISIBLE_DEVICES` ile seçildi. Ölçüm betiğinin telemetrisi (NVML, nvidia-smi) eskiden
hep 0 numaralı kartı okuyordu; `1.0.1-mgpu` kopyası ölçülen kartı okur, GEMM kodu aynıdır.
Her dosyada kart adı ve PCIe genişliği testle doğrulanır.

    python -m seikilos compare --stok fixtures/phainou/stock.json --unlock fixtures/phainou/unlocked-twocard.json
    python -m seikilos compare --stok fixtures/stock.json --unlock fixtures/hoson-ikikart/unlocked.json

| Yol | 3090 stok | 3090 unlock (iki kart) | Oran | 3060 stok* | 3060 unlock (iki kart, x4) | Oran |
|---|---:|---:|---|---:|---:|---|
| fp16_fp32acc | 69.42 | 123.18 | ×1.774 | 25.83 | 48.21 | ×1.866 |
| bf16_fp32acc | 69.35 | 129.51 | ×1.868 | 25.57 | 49.88 | ×1.951 |
| tf32 | 33.79 | 65.23 | ×1.930 | 12.26 | 25.71 | ×2.096 |
| fp16_fp16acc (kontrol) | 133.13 | 131.04 | ×0.984 | 47.89 | 47.54 | ×0.993 |
| fp32 (kontrol) | 23.59 | 24.88 | ×1.055 | 7.85 | 8.20 | ×1.044 |

Hüküm: iki kart için de **ayırt edici: EVET**, kontrol yolları düz.

- İkinci kart 3090'ın kazancını düşürmedi: tek kartlı ölçümle (×1,67–1,93) aynı aralık.
- 3060'ın x4 bağlantısı GEMM hızını etkilemedi: hesap kartın içinde döner, veri yolu kullanılmaz.
- \* **3060 stok değeri bu makinede değil.** Aynı kartın (aynı VBIOS) Ekim ölçümü: başka
  anakart, PCIe x16, sürücü 621.01. seikilos sürücü farkını uyarı olarak yazar. Bu makinede
  ayrı bir kilitsiz 3060 ölçümü planlanmıyor; kontrol yollarının düz kalması (×0,99 / ×1,04)
  oranın sürücü ya da saat farkından gelmediğini destekler.

## ✓ Testler

    python -m unittest discover -s tests -v

66 test: yükleme/şema, yeniden hesap, makulluk, karşılaştırma, kontrol grubu mantığı,
rapor üretimi ve kişisel veri temizliği.

## ⊘ Neyi yapmaz

- Donanıma yazmaz, GPU register'ı okumaz, sürücü yüklemez.
- Ölçüm **yapmaz**; yalnız var olan ölçüm dosyalarını denetler.
- Vendor firmware, imza, USB imajı veya özel anahtar **içermez**.
- Bir unlock'un kalıcı olduğunu kanıtlamaz; yalnız verilen koşumların matematiğini denetler.
- Oyun FPS'i veya LLM token/s hızını ölçmez (kart ölçümleri phainou ve hoson depolarında).

## ⚠ Yöntem sınırları

- **Oturum kimliği:** Araç koşum tarihlerini karşılaştırır. Aynı tarihte birden çok
  açılış gerçekleşebileceği için oturum kimliği ayrıca doğrulanmalıdır.
- **NVML örneklemesi:** Saat/güç ortalamaları az örnekle güvenilmez. Araç örnek sayısı eşiğin
  altındaysa uyarır.
- **Ortam eşleşmesi:** Sürücü, VBIOS veya GPU adı farklıysa uyarır; ama CPU, RAM, arka plan
  yükü gibi faktörleri göremez.
- **TF32 tek referans:** Bir stok baseline'da tf32 yolu yoksa oran hesaplanamaz; araç bunu
  "yalnız unlock'ta olan yollar" olarak listeler.

## § Lisans · License

MIT — bkz. LICENSE.

---

## ⌬ Usage and Methodology (English)

**seikilos does not measure anything.** It reads already-captured GPU GEMM benchmark
JSON files and audits their arithmetic, plausibility and comparison logic. It
never touches hardware, loads a driver, reads GPU registers, or runs a kernel.
Zero third-party dependencies (Python standard library only).

### Why it exists

A speed-up claim ("unlock gave 2x") is only defensible if three things hold:

1. **The arithmetic is right** — TFLOPS = FLOP / time. It can be misreported.
2. **The numbers are physically plausible** — an RTX 3060 cannot produce 1396 TFLOPS.
3. **The comparison is fair** — control paths must stay flat, and stock/unlock runs
   must share protocol, driver, VBIOS and boot.

seikilos checks all three and refuses to reduce a result to a single flattering ratio.

### Install and run

    git clone https://github.com/threnosgames/seikilos-gpu-bench
    cd seikilos
    python -m seikilos validate  fixtures/stock.json
    python -m seikilos recompute fixtures/unlocked.json
    python -m seikilos compare   --stok fixtures/stock.json --unlock fixtures/unlocked.json

No installation step is required: every subcommand runs from the repository root
with the standard library alone. Python 3.9, 3.11 and 3.12 are tested in CI.

### Commands

| Command | Purpose |
|---|---|
| `validate <file...>` | Schema, arithmetic and plausibility checks. Exit 1 on any real problem. |
| `recompute <file>` | Recompute TFLOPS from `flop` and `sure_ms.medyan` and show the delta. |
| `compare --stok <f> --unlock <f>` | Ratio table, control-path verdict, discriminative verdict. |

### Key options

| Option | Effect |
|---|---|
| `--stok` (repeatable) | Supply two or more stock baselines. Ratios are computed as a full cross-product and reported as a min–max range. |
| `--unlock` (repeatable) | Supply one or more unlocked runs. |
| `--control-tolerance X` | Threshold for "control path stayed flat". A control ratio outside 1 ± X is reported as DEVIATED and destroys the discriminative verdict. The effective value is printed in the report. |
| `validate --strict` | Fail (exit 1) when `provenance` is not `measured`. |
| `--allow-non-measured` | `compare` refuses non-`measured` input by default; this overrides it and keeps the warning visible. |

### Provenance is enforced, not just recorded

Every measurement file carries `provenance`: `measured`, `fixture` or `simulated`.
`validate` warns on anything that is not `measured` and fails under `--strict`.
`compare` **refuses to run** on non-`measured` input unless `--allow-non-measured`
is passed, and the report always carries the warning. This makes it hard to pass
synthetic data off as a real measurement.

### Warnings that matter

seikilos emits an explicit warning when the two sides are not comparable:

- stock and unlocked runs come from **different boots/dates**
- **different driver**, **VBIOS** or GPU name
- **different `protocol.size` / `protocol.iters` / `protocol.warmup`**
  — a different iteration count changes thermal and power-throttle behaviour and
  can shift ratios on its own
- **fewer than 10 NVML samples** — clock and power averages are then indicative only

These are reported, never silently swallowed. A comparison with warnings is still
printed with its warnings. Capture dates alone cannot identify a boot session.

### Report output

`compare` writes UTF-8 Markdown to stdout and, with `--json-out PATH`, a
machine-readable JSON summary that includes every stock value, the median and the
ratio range, plus the effective control tolerance.

### Scope and limits

- Scope is **GEMM benchmark JSON only**. LLM token-rate data uses a different shape
  and is out of scope for the GEMM schema by design.
- It cannot verify that a measurement was honestly produced — only that it is
  internally consistent, physically plausible and fairly compared.
- It does not measure, does not benchmark, and does not modify any system.

### ᚠᚨᛁᚾᛟᚢ Second example: phainou · RTX 3090 (GA102)

`fixtures/phainou/` holds a real stock run and two real unlocked runs from a Zotac
RTX 3090 on an ASUS TUF B360-PRO GAMING (driver 610.88, nv-uefi-unlocker v2.2.1),
all at the same protocol (4096³, 300 iterations). Primary paths rose ×1.67–1.93
while both control paths stayed within ±10 % (discriminative: yes). Run `validate`
with `--max-tflops 285`: the card's FP16-accumulate control path is ~133 TF at stock,
above the 100 TF default chosen for the RTX 3060. A two-card boot (3090 + 3060) on
9 Dec 2026 completed the unlock transaction on both cards; GEMM runs in the same
boot gave ×1.77–1.93 on the 3090 and ×1.87–2.10 on the 3060 (PCIe 3.0 x4) with flat
control paths. The 3060 stock reference is the same card measured in October on
another board and driver; seikilos reports the driver difference.

---
**Threnos Games** · ᛊᛖᛁᚲᛁᛚᛟᛊ · github.com/threnosgames/seikilos-gpu-bench
