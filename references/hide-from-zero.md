# 从零隐藏方案库（设备从未隐藏过时用）

目标：在一台**已 root 但没装过任何隐藏模块**的设备上，按层把隐藏栈搭起来，让检测器（春秋 / Maple / 同类）命中降到可接受范围。本文件只负责"选方案 + 装什么 + 顺序"，装完后的命中处理回到 `fix-matrix.md`。

**硬规则：档位与每一层用哪个模块，都必须先用 `interaction_ask` 问过用户再装。** 不要因为"标准做法就是这样"就自行决定。见 §4 询问模板。

**当前（2026-11）热门组合**：元模块（NoMount，部分管理器自带）+ Zygisk-Next + HMA-OSS + OhMyKeymint + fgetpriority。问用户时把它作为"推荐项"摆出来，但仍然让用户自己选。

**Shamiko 已不作为候选**：Zygisk-Next 已内置挂载卸载 / 隐藏功能，再装 Shamiko 是重复同层，会打架。

## 目录

- §1 先勘察（决定可选分支）
- §2 隐藏分层与每层候选模块
- §3 三档预设（最小 / 标准 / 完整）+ 仅应用隐藏
- §4 询问用户的模板（必做）
- §5 安装顺序与命令
- §6 每层装完的配置清单
- §7 验证与收尾
- §8 不要在从零阶段做的事

## §1 先勘察（决定可选分支）

照 `device-playbook.md` §1 跑一遍，重点拿四样，直接决定 §2 每层能选什么：

| 勘察项 | 命令 | 影响 |
|---|---|---|
| root 管理器域 | `su -c id`（`ksu` / `magisk` / `apatchd`） | 决定 Zygisk 实现、挂载隐藏、SELinux 隐藏走哪条线 |
| 内核是否带 SUSFS | `su -c "zcat /proc/config.gz | grep KSU_SUSFS"` 或 `su -c "cat /sys/fs/susfs/version"` | 带 → 走 SUSFS 隐藏路径；不带 → KSU 可用 ReSuSFS 的 LKM 补 |
| 现有模块 | `ls /data/adb/modules` | **非空**说明设备不是"从未隐藏"，改走 `fix-matrix.md`，不要叠加 |
| 检测器 | `pm list packages -3` | 没装就先让用户装一个，否则没有基线可测 |
| SELinux | `getenforce` | `Permissive` 本身就是命中项，先问用户是否改回 `Enforcing` |

**先测基线**：动任何东西前跑一次检测器，把命中列表截图 / 抄下来。后面每装一层都对比这份基线，哪条新增就是哪一层带来的。

## §2 隐藏分层与每层候选模块

每层**只选一个**，同层装两个会互相打架（见 `fix-matrix.md` 互相牵制）。版本随时间变，装之前查最新 release。

| 层 | 解决的检测向量 | 候选（按 root 域分） | 取舍说明 |
|---|---|---|---|
| **L1 Zygisk 实现** | 给 L2–L5 提供注入；本身会被 `Zygisk detected` 命中 | **Zygisk-Next**（闭源、当前热门、**已内置挂载卸载 / 隐藏，不需要 Shamiko**）/ **NeoZygisk**（ptrace 注入、FOSS、擦注入痕迹）/ **ReZygisk**（C 重写、FOSS）/ Magisk 自带 Zygisk（最易命中，有条件就换） | 任何 root 域都首选 Zygisk-Next；同层只留一个 |
| **L2 挂载隐藏** | 挂载间隙、mountinfo、Magic Mount、Mount Detector、异常挂载 | **元模块 NoMount**（部分 KSU / APatch 管理器自带，自带就直接用）/ Hybrid-Mount / **SUSFS**（内核自带，或 KSU 刷 ReSuSFS 自动挂 LKM）/ Zygisk-Next 内置卸载 | **元模块与 Zygisk-Next 内置卸载二选一**，都开会互相打架；原厂 Overlay / APEX / EROFS 不是证据，别为它们动刀 |
| **L3 Root 痕迹** | su 二进制、管理器包、ksu 特征、loop device | KSU/SukiSU：Zygisk-Next 内置卸载对检测器生效（或管理器「卸载模块」）+ 元模块；APatch：**NoHello.kpm** + 排除列表 | 别给检测器 root；`/apex/com.android.virt/bin/su` 这类移走或去执行位。**不装 Shamiko** |
| **L4 应用可见性 / 侧信道** | 风险应用、隐藏应用列表、发现 ROOT 管理器、HMA 或许存在、隐藏应用列表生效2、Zygisk 侧信道 | **HMA-OSS**（Zygisk 版优先于 Xposed 版）：黑名单模式 + 模板 `detector_apps` / `root_apps` / `xposed` / `sus_apps`；**fgetpriority**（修 getpriority 侧信道，压「隐藏应用列表生效2」类）；**FuseFixer** 补 `/sdcard/Android/data` 通道 | 只藏真正要藏的；**不要**勾输入法 / 无障碍 / 商店预设；对检测器关 `hideInstallationSource` |
| **L5 SELinux / 侧信道** | 检测到 ROOT 权限、SELinux 策略、Current-app-root-domain-trace、Abnormal Environment | KSU/SukiSU：管理器「隐藏 SELinux 修改」重打镜像；APatch：`SELinux_Hook.kpm` + `NoHello.kpm`；Magisk：需 KPM 支持（KPatch-Next-EXP / KPM-Manager），否则这层只能靠 Zygisk-Next 内置隐藏 | 这层涉及重打镜像 / 刷 kpm，**不可逆风险**，必须单独问 |
| **L6 密钥 / TEE** | Bootloader unlock、AOSP 密钥、证书吊销、Tampered Attestation Key | **OhMyKeymint**（当前热门首选）/ **TEESimulator-RS**（+ Tricky-addon-Enhanced WebUI）；原版 TrickyStore 已落后 | 需要用户提供 keybox；没有 keybox 就只能压一部分。会改变设备证明状态，**单独问** |
| **L7 残留 / 元数据** | Futile hide、Suspicious Surroundings、tmp denied、fdinfo 采样 | 装 **FuseFixer**；`rm -rf /data/local/tmp` 后重启；`chmod 771` + `chown shell:shell`；inode 高 → **Inode-Hijacker**；长期开 adb → **ADB-Trace-Cleaner** | 这层零风险，默认都做 |
| **L8 属性 / 完整性** | Property Modified、PIF 残留、Found property、avb 校验 | **从零阶段默认不装 PIF / 改机 / Sensitive Props**；只有用户明确要过 Play Integrity 才装（KOWX712 fork） | 属性伪装类模块本身就是春秋 / Maple 的命中源；为过检测器而装它等于反向操作 |

## §3 三档预设 + 仅应用隐藏

拿给用户选的"档位"，每档是 §2 的一套组合。默认推荐 **A**，用户要更稳再升。

| 档位 | 组合 | 适合 | 风险 |
|---|---|---|---|
| **A 最小集（推荐起点）** | L2 元模块 NoMount + L1 Zygisk-Next + L4 HMA-OSS + fgetpriority + L7 残留清理 | 第一次隐藏、想先看效果；就是当前热门组合去掉密钥模块 | 低；全部可卸载回退 |
| **B 标准集** | A + L3 Root 痕迹（Zygisk-Next 内置卸载 / NoHello.kpm / 管理器卸载） + L5 SELinux 隐藏 | 检测器仍报 Root / SELinux 族 | 中；L5 可能要重打镜像或刷 kpm |
| **C 完整集（热门组合全量）** | B + L6 OhMyKeymint + Inode-Hijacker + ADB-Trace-Cleaner | 要同时过 TEE / attestation 条目 | 高；keybox 相关操作不可逆 |
| **D 仅应用隐藏** | 只装 HMA-OSS（可 Zygisk 可 Xposed 版） | 不想碰 root 隐藏，只想让某几个 app 看不到 root 管理器 / Xposed | 最低；对检测器几乎无效（会报 Root 族） |

**同一台机器上从 A 升 B 再升 C**，每升一档重启 + 复测，记下新增命中。不要一次装满 C。

## §4 询问用户的模板（必做）

**在装任何模块之前**，用 `interaction_ask` 一次问完（≤4 题），拿到答案再动手。推荐题组：

1. **单选 · 档位**：A 最小集 / B 标准集 / C 完整集 / D 仅应用隐藏 —— 描述里写清每档装什么、风险是什么；A 档描述里点名"当前热门组合：NoMount + Zygisk-Next + HMA-OSS + fgetpriority"。
2. **多选 · 允许触碰的层**：挂载隐藏（元模块 / SUSFS） / Zygisk-Next（替换现有） / HMA-OSS + fgetpriority / Root 痕迹（Zygisk-Next 内置卸载 / kpm） / SELinux 隐藏（可能重打镜像） / 密钥模块 OhMyKeymint（需 keybox） / 残留清理。用户没勾的层一律不装。
3. **单选 · Zygisk 实现偏好**（勾了才问）：Zygisk-Next（推荐，内置隐藏）/ NeoZygisk（FOSS）/ ReZygisk（FOSS）/ 保持 Magisk 自带。
4. **多选 · 隐藏范围**（勾了 HMA-OSS 才问）：只对检测器 / 检测器 + root 管理器 + Xposed / 按黑名单模板（`detector_apps` + `root_apps` + `xposed` + `sus_apps`）。

规则：

- 用户选了 **C** 但没勾"密钥模块"或没 keybox → 退回 B，并说明缺什么。
- 用户选了 **元模块** 又想开 **Zygisk-Next 内置卸载** → 指出同层冲突，让二选一。
- 用户提到 **Shamiko** → 说明 Zygisk-Next 已内置同功能，装了会重复打架，不建议。
- 任何要重打镜像 / 刷 kpm / 换 keybox 的操作，在动手前再单独确认一次。
- 用户给出的答案写进本次会话的执行记录，装完汇报时逐项对账。

## §5 安装顺序与命令

顺序固定：**L7 清理 → L1 Zygisk → L2 挂载 → L4 HMA → 重启复测 → L3 → L5 → 重启复测 → L6 → 重启复测**。先装低风险的，再装高风险的，中间留复测点。

模块安装（zip 先 `adb push` 到 `/data/local/tmp/`，装完立刻删）：

```bash
# KernelSU / SukiSU
adb -s <serial> shell 'su -c "ksud module install /data/local/tmp/<mod>.zip"'
# Magisk / Magisk Alpha
adb -s <serial> shell 'su -c "magisk --install-module /data/local/tmp/<mod>.zip"'
# APatch
adb -s <serial> shell 'su -c "apd module install /data/local/tmp/<mod>.zip"'
adb -s <serial> shell 'su -c "rm -f /data/local/tmp/<mod>.zip"'
adb -s <serial> reboot
```

Xposed 版模块（HMA-OSS Xposed 版、LSPosed 作用域）用 `adb install` 装 apk，然后在 LSPosed 里勾作用域——这步需要用户在手机上点，adb 不能代做，用 `interaction_request_action` 请用户接管。

**每装一个就重启一次、复测一次。** 不要一次推三个 zip 再重启，命中新增了你不知道是谁带来的。

## §6 每层装完的配置清单

| 层 | 装完必须做的配置 | 用什么验证 |
|---|---|---|
| L1 | Zygisk-Next：开「Zygisk 连接器」「匿名内存」；内置隐藏/卸载功能按 L2/L3 的选择开或关；NeoZygisk / ReZygisk 按各自 WebUI 默认 | 检测器 `Zygisk detected` 是否消失；`ls /data/adb/modules` 出现对应 id |
| L2 | 管理器自带 NoMount → 直接启用；否则装 NoMount / Hybrid-Mount 元模块。SUSFS 内核：KSU+ReSuSFS WebUI 默认强隐藏即可。**用了元模块就关 Zygisk-Next 内置卸载** | 挂载族条目数下降；`Zygisk-Next 内置卸载` 与 `元模块` 只留一个 |
| L3 | KSU：Zygisk-Next 内置卸载对检测器生效（或管理器里对检测器开「卸载模块」）；APatch：NoHello.kpm 加载 + 检测器进排除列表 | `su -c id` 仍正常；检测器拿不到 root 弹窗 |
| L4 | HMA-OSS：黑名单模式；模板按 §4 第 4 题勾；`hideInstallationSource=false`（用 `scripts/hma_scope_set.py`）；装 fgetpriority 并重启；改完 `am force-stop` 检测器 **和** `org.frknkrc44.hma_oss` | `filter_count.json` 的 `packageManagerCount` 增长、`installerCount` 停涨；「隐藏应用列表生效2」消失 |
| L5 | KSU：开「隐藏 SELinux 修改」→ 重打镜像 → 重启；APatch：刷 `SELinux_Hook.kpm` / `NoHello.kpm` | `getenforce` 仍 `Enforcing`；SELinux 族条目下降 |
| L6 | 密钥模块装好 → `/data/adb/tricky_store/target.txt` 写入检测器包名（加 `!` 强制）→ 放 keybox → 删 `security_patch.txt` → **重启** | 春秋 `Bootloader unlock` / `AOSP密钥` 变化；`Tampered Attestation Key(16/31)` 是误报别管 |
| L7 | `rm -rf /data/local/tmp` → 重启 → `chmod 771` + `chown shell:shell`；inode >10000 再上 Inode-Hijacker | `ls -ldZ /data/local/tmp` 为 `shell:shell 771`；Futile hide 族消失 |

## §7 验证与收尾

1. **每层对比基线**：记下"装前 → 装后"的命中差。新增命中就是这层带来的，要么换模块要么按 `fix-matrix.md` 处理。
2. **硬证据优先**：`filter_count.json` 计数、`/data/adb/modules` 列表、`getprop | grep -iE "spoof|pihooks|resetprop"` 为空、`ls -ldZ /data/local/tmp`。
3. **开机等 20 秒–5 分钟再测**，挂载类条目未收敛会假命中。
4. **收尾汇报**必须包含：装了哪些模块（id + 版本）、每层选的是哪个候选、改了哪些配置、备份在哪、怎么逐层回退（`touch <id>/disable` → 重启 → 卸载）、还剩哪些族没处理。
5. 从零搭完后仍命中的，**回到 `fix-matrix.md` 走条目路径**，不要再往从零方案里叠模块。

## §8 不要在从零阶段做的事

- 不装 PIF / 改机 / Sensitive Props 去"过检测器"——它们是属性族命中源，不是解药。
- 不装 Shamiko：Zygisk-Next 已内置同层功能，叠加只会打架。
- 不装两套 Zygisk 实现、两套挂载隐藏（元模块 vs Zygisk-Next 内置卸载）、两套应用隐藏；同层只留一个。
- 不勾 HMA 的输入法 / 无障碍 / 商店预设（会造 `环境存疑1`、`Zygote 存在异常` 类新条目）。
- 不对检测器开 `hideInstallationSource`（会直接造"隐藏应用列表生效2"）。
- 不给检测器 root，不保留带执行位的提权二进制。
- 刚开机、正在通话 / 游戏时不重启；整机重启前先说一声。
