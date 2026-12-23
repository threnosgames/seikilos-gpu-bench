# seikilos-gpu-bench

**Checks whether a GPU speed-up claim holds up.** You give it benchmark files from before and after a change. It recomputes the numbers, rejects physically impossible results, and tells you whether the gain is real or just clock speed and noise.

[![ci](https://github.com/threnosgames/seikilos-gpu-bench/actions/workflows/ci.yml/badge.svg)](https://github.com/threnosgames/seikilos-gpu-bench/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%20%7C%203.11%20%7C%203.12-blue)](pyproject.toml)

English (this page) · [Türkçe](README.tr.md) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md)

## Why

"It got 2x faster" is easy to say and easy to get wrong. This tool asks three questions:

1. **Is the arithmetic right?** TFLOPS is recomputed from operations and time.
2. **Is the number possible?** One of the bundled test files claims about 1,400 TFLOPS on an RTX 3060. The tool rejects it.
3. **Did only the right things get faster?** A real Tensor unlock speeds up some compute paths and leaves the control paths flat. If everything moved together, the claim is weak.

It also warns when the two runs are not comparable, for example with a different driver or a different number of iterations.

## Example: RTX 3090, before and after a Tensor unlock

Measured on 8 December 2026 with cuBLAS GEMM, 4096³, 300 iterations. One stock run and two unlocked runs.

| Path | Role | Stock (TFLOPS) | Unlocked (TFLOPS) | Ratio |
|---|---|---:|---:|---:|
| fp16, fp32 accumulate | should rise | 69.4 | 116.2–118.8 | ×1.67–1.71 |
| bf16, fp32 accumulate | should rise | 69.3 | 129.4–130.3 | ×1.87–1.88 |
| tf32 | should rise | 33.8 | 65.3 | ×1.93 |
| fp16, fp16 accumulate | control | 133.2 | 131.9 | ×0.99 |
| fp32 | control | 23.6 | 25.1 | ×1.06 |

Verdict: the three target paths rose and both controls stayed within ±10%, so the effect is specific to the unlock. The raw files are in [`fixtures/phainou/`](fixtures/phainou/), so you can repeat the check yourself.

This gain applies to certain AI and compute workloads. It does not make games faster.

## Try it

Python 3.9 or newer. Nothing else to install.

```
git clone https://github.com/threnosgames/seikilos-gpu-bench
cd seikilos-gpu-bench
python -m seikilos compare --stok fixtures/phainou/stock.json --unlock fixtures/phainou/unlocked-set2.json --unlock fixtures/phainou/unlocked-set3.json
```

`--stok` means "stock". The report text is in Turkish for now.

| Command | What it does |
|---|---|
| `validate <file>` | Checks one file. Exits with 1 if it finds a problem. |
| `recompute <file>` | Recomputes TFLOPS and shows the difference. |
| `compare --stok <file> --unlock <file>` | Compares runs and gives a verdict. |

Run the 66 tests with `python -m unittest discover -s tests`. All options are in [Usage and methodology](docs/METHODOLOGY.md).

## What it cannot do

- The `seikilos` package audits existing files and never touches your hardware. Separate scripts in [`tools/`](tools/) do the measuring and the tuning. The tuning scripts change GPU settings, so read them first.
- It cannot prove that a file was produced honestly, only that it is consistent, plausible and fairly compared.
- It does not measure game FPS or language model speed.

## Results per card

- [phainou-rtx3090-unlock](https://github.com/threnosgames/phainou-rtx3090-unlock): RTX 3090 results, undervolt profile and raw logs
- [hoson-rtx3060-unlock](https://github.com/threnosgames/hoson-rtx3060-unlock): RTX 3060 results, undervolt profile and raw logs

## About the name

The names come from the Seikilos epitaph, a tombstone found in Aydın, Türkiye. It carries the oldest complete surviving song with its musical notation. The song begins *hoson zēs, phainou*: "while you live, shine". The rune symbols used across the three repositories are explained on the [Turkish page](README.tr.md).

## License

MIT, see [LICENSE](LICENSE). The unlock itself is done by [nv-uefi-unlocker](https://github.com/physicsdolphin/nv-uefi-unlocker), a separate GPL-2.0 project. None of its files, and no NVIDIA firmware, are included here.
