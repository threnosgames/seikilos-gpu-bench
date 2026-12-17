<!-- seikilos · Threnos Games -->
```
ᛊ ᛖ ᛁ ᚲ ᛁ ᛚ ᛟ ᛊ   ░▒▓  s e i k i l o s  ▓▒░   Threnos Games
ᚠ ᚨ ᛁ ᚾ ░ 1 0 1 1 ░ ᚺ ᛟ ᛊ ᛟ ░ ⚡ ♨ ≋ ◴ ▓ ⟁ ↺ ⌬ ░ ᚢ ᚡ ░ 0 1 1 0 ░ ᛗ
░ ᛞ ░ ᚲ ░ 0 ░ ᛁ ░ ⟁ ░ 1 ░ ᚨ ░ ◴ ░ ᛏ ░ 0 ░ ≋ ░ ᛒ ░ 1 ░ ♨ ░ ᚷ ░ 0 ░ ⚡
```

# ᛊᛖᛁᚲᛁᛚᛟᛊ ░ seikilos

**Threnos Games** · 双节点 GPU 解锁、调校与证据仓库

**ᛚ 语言：** [Türkçe](README.md) · [English](README.en.md) · 简体中文（本页）· [Русский](README.ru.md)

> 原名 `gpuqa`，旧地址会自动跳转到这里。完整参考文档为土耳其语版 [README.md](README.md)。

## ⌬ 符号表

| 符号 | 含义 |
|:---:|---|
| ᛊᛖᛁᚲᛁᛚᛟᛊ | 仓库：seikilos |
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

### ᛊ 名称由来

**塞基洛斯墓志铭**（Seikilos epitaph）是在土耳其艾登（古称特拉雷斯 Tralles）附近发现的一块墓碑，
上面刻有现存最古老的、连同乐谱完整保存下来的歌曲（约公元 1 世纪）。歌词第一句是
**Ὅσον ζῇς, φαίνου**（*hoson zēs, phainou*），意为"活着的时候，就要闪耀"。节点名称即取自这一句：
**phainou**（"闪耀"）为大节点，**hoson**（"只要……时"）为小节点。

## ᚢ Tensor 解锁（`unlock/`）

在 Ampere 架构显卡（GA102、GA106）上，输入为 FP16/BF16/TF32 且**以 FP32 累加**的 Tensor 路径，
出厂时被限制为半速。开源工具 **nv-uefi-unlocker**（GPL-2.0）通过一个 UEFI 程序，在 Windows 启动之前
解除这一限制。本仓库**不包含**该工具，只包含 Threnos Games 在两块显卡上实施的方法、测量工具和证据。

| ᛊ | ᚠᚨᛁᚾᛟᚢ phainou · RTX 3090 | ᚺᛟᛊᛟᚾ hoson · RTX 3060 |
|---|---|---|
| ⌬ 芯片 | GA102 | GA106 |
| ᚢ 工具版本 | nv-uefi-unlocker v2.2.1 | v2.1.11（10 月），v2.2.1（双卡，12 月） |
| ▓ fp16_fp32acc | 69.42 → 118.79 TF（×1.71） | 25.83 → 44.81 TF（×1.73） |
| ▓ bf16_fp32acc | 69.35 → 129.48 TF（×1.87） | 25.57 → 49.37 TF（×1.93） |
| ▓ tf32 | 33.79 → 65.31 TF（×1.93） | 12.26 → 25.08 TF（×2.05） |
| ⟁ 对照路径 | ×0.99 / ×1.06（持平） | ×1.01 / ×1.02（持平） |
| ✓ 结论 | 能有效区分：是 | 能有效区分：是 |

**实施步骤（摘要）：**
1. ⌬ 用 `unlock/tools/DONANIM_KONTROLU.cmd` 生成只读的硬件报告（Secure Boot、BitLocker、GPU 识别信息）。
2. ▓ 用 `unlock/tools/benchmark_baseline.py` 进行**原厂状态**的 GEMM 测量（cuBLAS，4096³，300 次迭代）。
3. ᚢ 按照官方文档，将 nv-uefi-unlocker 官方发布版写入 U 盘。开机时从 U 盘确认解锁，然后启动 Windows。
4. ▓ 用同一脚本、同一测量协议再测一次。双卡时使用 `unlock/tools/iki-kart-olcum.ps1`。
5. ✓ `python -m seikilos compare` 对比原厂与解锁后的结果。如果对照路径没有保持持平，结果作废。

**使用前须知：**
- ↺ **解锁不是永久性的。** 不会写入 VBIOS 或闪存，每次冷启动都要重新执行。不插 U 盘启动或进入睡眠（S3）后，显卡会恢复原厂状态。回滚方法：关机，再开机。
- ⚠ 性能提升**只出现在以 FP32 累加的 Tensor 运算中**（部分 AI 与计算负载）。游戏性能**没有**提升。
- ⚠ 有一次尝试不用 U 盘自动完成启动时，系统出现了 `VIDEO_TDR_FAILURE (0x116)` 崩溃。因此推荐的方式是**手动从 U 盘启动**。
- ⊘ 本仓库**不包含**、今后也不会包含 NVIDIA 固件文件、解锁程序的二进制文件或特定机器的启动备份。请只从官方来源下载工具。
- § 风险自负。请先查看显卡厂商的保修条款。

## ᚢᚡ 调校配置（`tuning/`）

| 配置 | 节点 | ⟁ 曲线 | ⚡ 功耗 | ≋ 风扇 |
|---|---|---|---|---|
| `phainou-uv-v2` | ᚠᚨᛁᚾᛟᚢ | 原厂曲线 +105 MHz，**875 mV 起锁定 1800 MHz** | 91 % = 318.5 W | 不改动（由 FanControl 控制） |
| `hoson-uv-v1` | ᚺᛟᛊᛟᚾ | 原厂曲线 +100 MHz，上限 1800 MHz（约 950 mV） | 88 % = 149.6 W | 不改动（由 FanControl 控制） |

- `tuning/profiles/*.cfg`：MSI Afterburner 的 `[Profile4]` 配置段。风扇字段留空，Afterburner 不会改动风扇。
- `tuning/profiles/*_vf.csv`：同一条曲线的可读版本。
- `tuning/scripts/`：配置生成脚本、`uygula.ps1`（应用，先自动备份）和 `geri_al.ps1`（↺ 回滚）。

⌬ 测量数据，2026 年 12 月 14 日（FurMark 2 Vulkan 与 GTA 游戏内，取负载下最后 60 秒的平均值）：

| 节点 | 设置 | ▓ 负载 | ♨ 最高 | ⚡ W | ◴ MHz | FPS |
|---|---|---|---:|---:|---:|---:|
| ᚠᚨᛁᚾᛟᚢ | 原厂 350 W | FurMark | 75 | 349 | 1535 | 202 |
| ᚠᚨᛁᚾᛟᚢ | **phainou-uv-v2** | FurMark | 69 | 319 | 1409 | **197** |
| ᚠᚨᛁᚾᛟᚢ | **phainou-uv-v2** | GTA，5 分钟 | 54 | 193 | 1785 | — |
| ᚺᛟᛊᛟᚾ | 曲线 170 W | FurMark | 64 | 170 | 1594 | 117 |
| ᚺᛟᛊᛟᚾ | **hoson-uv-v1** | FurMark | 57 | 150 | 1501 | **111** |

phainou：FPS 降低 2.5 %，功耗降低 30 W，温度降低 5 °C。hoson：FPS 降低 5 %，功耗降低 20 W，温度降低 7 °C。
原始日志位于 `tuning/measurements/raw/`。⚠ 每块显卡都不同，请先在自己的硬件上检查稳定性和温度。

## ⌬ GEMM 证据审核工具（`seikilos` Python 包）

`seikilos` 不做任何测量，也不访问硬件。它读取基准测试的 JSON 文件，检查三件事：计算是否正确
（TFLOPS = FLOP / 时间）、数值在物理上是否可能、对照路径是否保持持平。仅依赖标准库，需 Python 3.9 及以上版本。

    python -m seikilos validate  fixtures/stock.json
    python -m seikilos recompute fixtures/unlocked.json
    python -m seikilos compare   --stok fixtures/stock.json --unlock fixtures/unlocked.json
    python -m unittest discover -s tests

全部选项见 [README.md](README.md) 末尾的英文部分。

## § 许可证

MIT，见 [LICENSE](LICENSE)。nv-uefi-unlocker 是采用 GPL-2.0 的独立项目，不属于本仓库。

---
**Threnos Games** · ᛊᛖᛁᚲᛁᛚᛟᛊ · github.com/threnosgames/seikilos
