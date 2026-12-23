# Usage and methodology


**seikilos does not measure anything.** It reads already-captured GPU GEMM benchmark
JSON files and audits their arithmetic, plausibility and comparison logic. It
never touches hardware, loads a driver, reads GPU registers, or runs a kernel.
Zero third-party dependencies (Python standard library only).

## Why it exists

A speed-up claim ("unlock gave 2x") is only defensible if three things hold:

1. **The arithmetic is right** — TFLOPS = FLOP / time. It can be misreported.
2. **The numbers are physically plausible** — an RTX 3060 cannot produce 1396 TFLOPS.
3. **The comparison is fair** — control paths must stay flat, and stock/unlock runs
   must share protocol, driver, VBIOS and boot.

seikilos checks all three and refuses to reduce a result to a single flattering ratio.

## Install and run

    git clone https://github.com/threnosgames/seikilos-gpu-bench
    cd seikilos-gpu-bench
    python -m seikilos validate  fixtures/stock.json
    python -m seikilos recompute fixtures/unlocked.json
    python -m seikilos compare   --stok fixtures/stock.json --unlock fixtures/unlocked.json

No installation step is required: every subcommand runs from the repository root
with the standard library alone. Python 3.9, 3.11 and 3.12 are tested in CI.

## Commands

| Command | Purpose |
|---|---|
| `validate <file...>` | Schema, arithmetic and plausibility checks. Exit 1 on any real problem. |
| `recompute <file>` | Recompute TFLOPS from `flop` and `sure_ms.medyan` and show the delta. |
| `compare --stok <f> --unlock <f>` | Ratio table, control-path verdict, discriminative verdict. |

## Key options

| Option | Effect |
|---|---|
| `--stok` (repeatable) | Supply two or more stock baselines. Ratios are computed as a full cross-product and reported as a min–max range. |
| `--unlock` (repeatable) | Supply one or more unlocked runs. |
| `--control-tolerance X` | Threshold for "control path stayed flat". A control ratio outside 1 ± X is reported as DEVIATED and destroys the discriminative verdict. The effective value is printed in the report. |
| `validate --strict` | Fail (exit 1) when `provenance` is not `measured`. |
| `--allow-non-measured` | `compare` refuses non-`measured` input by default; this overrides it and keeps the warning visible. |

## Provenance is enforced, not just recorded

Every measurement file carries `provenance`: `measured`, `fixture` or `simulated`.
`validate` warns on anything that is not `measured` and fails under `--strict`.
`compare` **refuses to run** on non-`measured` input unless `--allow-non-measured`
is passed, and the report always carries the warning. This makes it hard to pass
synthetic data off as a real measurement.

## Warnings that matter

seikilos emits an explicit warning when the two sides are not comparable:

- stock and unlocked runs come from **different boots/dates**
- **different driver**, **VBIOS** or GPU name
- **different `protocol.size` / `protocol.iters` / `protocol.warmup`**
  — a different iteration count changes thermal and power-throttle behaviour and
  can shift ratios on its own
- **fewer than 10 NVML samples** — clock and power averages are then indicative only

These are reported, never silently swallowed. A comparison with warnings is still
printed with its warnings. Capture dates alone cannot identify a boot session.

## Report output

`compare` writes UTF-8 Markdown to stdout and, with `--json-out PATH`, a
machine-readable JSON summary that includes every stock value, the median and the
ratio range, plus the effective control tolerance.

## Scope and limits

- Scope is **GEMM benchmark JSON only**. LLM token-rate data uses a different shape
  and is out of scope for the GEMM schema by design.
- It cannot verify that a measurement was honestly produced — only that it is
  internally consistent, physically plausible and fairly compared.
- It does not measure, does not benchmark, and does not modify any system.

## ᚠᚨᛁᚾᛟᚢ Second example: phainou · RTX 3090 (GA102)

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
