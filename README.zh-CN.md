<!-- seikilos · Threnos Games -->
```
ᛊ ᛖ ᛁ ᚲ ᛁ ᛚ ᛟ ᛊ   ░▒▓  s e i k i l o s  ▓▒░   Threnos Games
ᚠ ᚨ ᛁ ᚾ ░ 1 0 1 1 ░ ᚺ ᛟ ᛊ ᛟ ░ ⚡ ♨ ≋ ◴ ▓ ⟁ ↺ ⌬ ░ ᚢ ᚡ ░ 0 1 1 0 ░ ᛗ
░ ᛞ ░ ᚲ ░ 0 ░ ᛁ ░ ⟁ ░ 1 ░ ᚨ ░ ◴ ░ ᛏ ░ 0 ░ ≋ ░ ᛒ ░ 1 ░ ♨ ░ ᚷ ░ 0 ░ ⚡
```

# ᛊᛖᛁᚲᛁᛚᛟᛊ ░ seikilos

**Threnos Games** · GPU 测量与证据审核

**ᛚ 语言：** [Türkçe](README.tr.md) · [English](README.md) · 简体中文（本页）· [Русский](README.ru.md)

> 原名 `gpuqa`，旧地址会自动跳转到这里。完整参考文档为土耳其语版 [README.tr.md](README.tr.md)。

## ⌬ 符号表

| 符号 | 含义 |
|:---:|---|
| ᛊᛖᛁᚲᛁᛚᛟᛊ | 仓库：seikilos-gpu-bench |
| ᚠᚨᛁᚾᛟᚢ | 节点 **phainou**（RTX 3090） |
| ᚺᛟᛊᛟᚾ | 节点 **hoson**（RTX 3060） |
| ᚢ | Tensor 解锁 |
| ᚢᚡ | 降压（undervolt） |
| ⚡ | 功耗上限 / 实际功耗（W） |
| ♨ | 温度（°C） |
| ≋ | 风扇 |
| ◴ | 核心频率（MHz） |
| ▓ | 负载（FurMark、游戏、GEMM） |
| ⟁ | V/F 曲线、对照路径 |
| ↺ | 回滚 |
| ⌬ | 测量 / 证据 |
| ✓ | 已验证 |
| ⊘ | 不包含 |
| ⚠ | 警告 |
| § | 许可证 / 责任 |

## ᛗ 节点

| 代号 | 卢恩字母 | 显卡 | 插槽 |
|---|---|---|---|
| `phainou` | ᚠᚨᛁᚾᛟᚢ | Zotac NVIDIA GeForce RTX 3090 Trinity（GA102，24 GB） | PCIe 3.0 x16 |
| `hoson` | ᚺᛟᛊᛟᚾ | MSI NVIDIA GeForce RTX 3060（GA106，12 GB） | PCIe 3.0 x4（芯片组） |

命名规则：`<节点>-<任务>-v<版本>`，全部小写，用连字符连接，例如 `phainou-uv-v2`。

## ᛟ 名称含义

三个仓库的名称都来自**塞基洛斯墓志铭**。这块墓碑发现于土耳其艾登（古城特拉勒斯附近），上面刻有现存最古老的完整歌曲及其乐谱（约公元 1 世纪）。歌曲第一句是 **Ὅσον ζῇς, φαίνου**（*hoson zēs, phainou*）："活着的时候，就要闪耀"。

| 仓库 | 词语 | 含义 | 内容 |
|---|---|---|---|
| **seikilos-gpu-bench** ← | Seikilos | 立碑刻歌之人的名字 | GPU 测量与证据审计工具 |
| [phainou-rtx3090-unlock](https://github.com/threnosgames/phainou-rtx3090-unlock) | φαίνου · phainou | "闪耀" | RTX 3090，性能更强的显卡 |
| [hoson-rtx3060-unlock](https://github.com/threnosgames/hoson-rtx3060-unlock) | ὅσον · hoson | "只要……的时候；在……期间" | RTX 3060 |

这些名称代表一种记录：测量、写下、留存。

## ᛗ 节点仓库

每块显卡的解锁结果、降压配置和测量数据都放在各自的仓库中。本仓库存放它们共用的审核工具和测量脚本。

| 仓库 | 显卡 | ᚢ 解锁（主要路径） | ᚢᚡ 配置 |
|---|---|---|---|
| [ᚠᚨᛁᚾᛟᚢ phainou](https://github.com/threnosgames/phainou-rtx3090-unlock) | RTX 3090（GA102） | ×1.71–1.93，对照路径持平 | `phainou-uv-v2` · 318.5 W |
| [ᚺᛟᛊᛟᚾ hoson](https://github.com/threnosgames/hoson-rtx3060-unlock) | RTX 3060（GA106） | ×1.63–1.80（TF32：无同协议原厂数据），对照路径持平 | `hoson-uv-v1` · 149.6 W |

## ⚙ 共用工具（`tools/`）

| 文件 | 用途 |
|---|---|
| `tools/measure/DONANIM_KONTROLU.cmd`、`gpu_inventory.ps1` | ⌬ 只读硬件报告（Secure Boot、BitLocker、GPU 识别信息），序列号会被遮蔽。 |
| `tools/measure/benchmark_baseline.py` | ▓ cuBLAS GEMM 测量（5 条路径，NVML 遥测）。用 `SEIKILOS_NVML_INDEX` 选择显卡。默认不写入主机名。 |
| `tools/measure/iki-kart-olcum.ps1` | ▓ 依次测量两块显卡，并用 `seikilos validate --strict` 检查每个 JSON。 |
| `tools/tuning/afterburner_profil.py` | ⟁ 根据显卡自身的原厂曲线生成 MSI Afterburner `[Profile4]`。 |
| `tools/tuning/uygula.ps1`、`geri_al.ps1` | ᚢᚡ 先备份再应用配置；↺ 从备份恢复（需管理员权限）。 |
| `tools/make-fixtures.js` | ⌬ 从测量 JSON 中去除个人信息字段并生成测试样本。 |

⊘ 本仓库不包含 NVIDIA 固件文件、nv-uefi-unlocker（GPL-2.0）二进制文件或特定机器的启动备份。

## ⌬ GEMM 证据审核工具（`seikilos` Python 包）

`seikilos` 不做任何测量，也不访问硬件。它读取基准测试的 JSON 文件，检查三件事：计算是否正确
（TFLOPS = FLOP / 时间）、数值在物理上是否可能、对照路径是否保持持平。仅依赖标准库，需 Python 3.9 及以上版本。

    python -m seikilos validate  fixtures/stock.json
    python -m seikilos recompute fixtures/unlocked.json
    python -m seikilos compare   --stok fixtures/stock.json --unlock fixtures/unlocked.json
    python -m unittest discover -s tests

全部选项见英文文档 [docs/METHODOLOGY.md](docs/METHODOLOGY.md)。

## § 许可证

MIT，见 [LICENSE](LICENSE)。nv-uefi-unlocker 是采用 GPL-2.0 的独立项目，不属于本仓库。

---
**Threnos Games** · ᛊᛖᛁᚲᛁᛚᛟᛊ · github.com/threnosgames/seikilos-gpu-bench
