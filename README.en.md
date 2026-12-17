<!-- seikilos · Threnos Games -->
```
ᛊ ᛖ ᛁ ᚲ ᛁ ᛚ ᛟ ᛊ   ░▒▓  s e i k i l o s  ▓▒░   Threnos Games
ᚠ ᚨ ᛁ ᚾ ░ 1 0 1 1 ░ ᚺ ᛟ ᛊ ᛟ ░ ⚡ ♨ ≋ ◴ ▓ ⟁ ↺ ⌬ ░ ᚢ ᚡ ░ 0 1 1 0 ░ ᛗ
░ ᛞ ░ ᚲ ░ 0 ░ ᛁ ░ ⟁ ░ 1 ░ ᚨ ░ ◴ ░ ᛏ ░ 0 ░ ≋ ░ ᛒ ░ 1 ░ ♨ ░ ᚷ ░ 0 ░ ⚡
```

# ᛊᛖᛁᚲᛁᛚᛟᛊ ░ seikilos

**Threnos Games** · GPU measurement and evidence audit

**ᛚ Language:** [Türkçe](README.md) · English (this page) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md)

> Formerly `gpuqa`; the old URL redirects here. The Turkish [README.md](README.md) is the full reference.

## ⌬ Symbol map

| Symbol | Meaning |
|:---:|---|
| ᛊᛖᛁᚲᛁᛚᛟᛊ | repository: seikilos-gpu-bench |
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

## ᛟ Name meaning

All three repositories take their names from the **Seikilos epitaph**. This tombstone was found in Aydın, near ancient Tralles. It carries the oldest complete surviving song with its musical notation (c. 1st century AD). The first line of the song is **Ὅσον ζῇς, φαίνου** (*hoson zēs, phainou*): "while you live, shine".

| Repository | Word | Meaning | Contents |
|---|---|---|---|
| **seikilos-gpu-bench** ← | Seikilos | the man who had the stone inscribed | GPU measurement and evidence audit tools |
| [phainou-rtx3090-unlock](https://github.com/threnosgames/phainou-rtx3090-unlock) | φαίνου · phainou | "shine" | RTX 3090, the stronger card |
| [hoson-rtx3060-unlock](https://github.com/threnosgames/hoson-rtx3060-unlock) | ὅσον · hoson | "while, as long as" | RTX 3060 |

The names describe a record: measured, written down, kept.

## ᛗ Node repositories

Each card's unlock results, undervolt profile and measurements live in its own repository.
This repository holds their shared audit tool and measurement scripts.

| Repository | Card | ᚢ Unlock (primary paths) | ᚢᚡ Profile |
|---|---|---|---|
| [ᚠᚨᛁᚾᛟᚢ phainou](https://github.com/threnosgames/phainou-rtx3090-unlock) | RTX 3090 (GA102) | ×1.71–1.93, controls flat | `phainou-uv-v2` · 318.5 W |
| [ᚺᛟᛊᛟᚾ hoson](https://github.com/threnosgames/hoson-rtx3060-unlock) | RTX 3060 (GA106) | ×1.63–1.80 (TF32: no matched stock), controls flat | `hoson-uv-v1` · 149.6 W |

## ⚙ Shared tools (`tools/`)

| File | Purpose |
|---|---|
| `tools/measure/DONANIM_KONTROLU.cmd`, `gpu_inventory.ps1` | ⌬ Read-only hardware report (Secure Boot, BitLocker, GPU identity). Serial numbers are masked. |
| `tools/measure/benchmark_baseline.py` | ▓ cuBLAS GEMM measurement (5 paths, NVML telemetry). Select the card with `SEIKILOS_NVML_INDEX`. The hostname is not written by default. |
| `tools/measure/iki-kart-olcum.ps1` | ▓ Measures two cards in turn and checks every JSON with `seikilos validate --strict`. |
| `tools/tuning/afterburner_profil.py` | ⟁ Builds an MSI Afterburner `[Profile4]` from the card's own stock curve. |
| `tools/tuning/uygula.ps1`, `geri_al.ps1` | ᚢᚡ Applies the profile after taking a backup; ↺ restores from the backup (administrator). |
| `tools/make-fixtures.js` | ⌬ Removes personal fields from measurement JSON and writes fixtures. |

⊘ This repository contains no NVIDIA firmware files, no nv-uefi-unlocker (GPL-2.0) binaries and no machine-specific boot backups.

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
**Threnos Games** · ᛊᛖᛁᚲᛁᛚᛟᛊ · github.com/threnosgames/seikilos-gpu-bench
