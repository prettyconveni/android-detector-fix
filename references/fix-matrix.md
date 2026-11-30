# 症候族 → 动作矩阵（先查这张表）

用法：拿到条目原文后，先判断它属于哪一族，再按"首个动作 → 升级动作"顺序做。**同族动作通常一次解决多条**，不要按条目逐条试。

先分三类，决定"改配置"还是"撤东西"：

1. **观察面类**（检测器从本进程/包管理器/挂载表"看到"的东西）：可隐藏、可收敛范围解决——包可见性、Hook、SELinux 视图、属性、挂载视图。
2. **真实改动类**（设备上确实多了一个模块/文件/属性/挂载）：只能撤——模块残留、外挂路径、改机属性、KPM、三方内核/ROM。
3. **不稳定 / 误报类**：先重测 2–3 次、等 5 分钟、换测试状态，再按族动。

| 族（关键词） | 典型条目 | 首个动作 | 升级动作 | 注意 |
|---|---|---|---|---|
| **包可见性 / 隐藏类** | 隐藏应用列表（已生效）、风险应用、隐藏工具、检测到 HMA、包可见性双路核对、系统组件可见性交叉、HMA或许存在 | 对检测器关掉「伪装安装来源 / hideInstallationSource」；隐藏范围收敛到只含真正要藏的应用，别带输入法/无障碍/商店 | 换 HMA-OSS 最新版、刷 `fgetpriority`、隐藏框架侧用 FuseFixer 修共享存储读取 | 关掉 `hideInstallationSource` 会少一层伪装，属正常取舍；HMA 与 Scene 是两个不同东西 |
| **属性 / 改机 / PIF** | Property Modified、avb校验异常、机型伪装、指纹一致性、Play Integrity Fix残留、Found property、属性区上下文 | 卸载改机 / PIF / 属性伪装模块，清 `system.prop` 与 `service.d` 脚本 | `resetprop` 单点回正（如 `ro.boot.vbmeta.avb_version 1.3`、`ro.secureboot.lockstate locked`）；SUSFS 伪装内核名 | `resetprop` 只改内存，重启失效；脚本必须落在 `/data/adb/service.d/` 且不要在别处再持久化，否则会造属性区空洞 |
| **挂载 / namespace** | 挂载间隙、mountinfo、异常挂载、Magic Mount、Mount loophole、Mount Detector(n)、挂载表漂移、FD/映射设备可见性 | Zygisk 实现模块排除策略设「仅还原挂载」 | 换元模块（Hybrid-Mount / NoMount）；SUSFS / PathMask 按展开详情里的路径隐藏；`umount /debug_ramdisk` | 与 root 管理器的"内核级卸载模块"只能二选一；原厂 OEM Overlay / APEX / EROFS 不是证据；开机 5 分钟内先等 |
| **密钥 / TEE** | AOSP密钥、Boot Hash不匹配、证书已吊销、密钥篡改、TEE损坏/伪造、Tampered Attestation Key、发现TrickyStore、Soter | 换/更新密钥模块（OhMyKeymint、TEESimulator-RS），配置 `/data/adb/tricky_store/target.txt` 与 keybox，删除 `security_patch.txt` | 按标签号处理（26 走补丁脚本、16/31 忽略）；两台模块互换；生成证书链模式 | 改 keybox / 补丁 / boot hash 后**必须重启**再测；keybox 与硬件 attestation 不可逆，动手前告知用户 |
| **SELinux / Root 域** | 检测 SELinux Policy 时发现可疑问题、检测到Root权限/Selinux修改、SELinux 状态/策略/上下文、ROOT进程、Current-app-root-domain-trace、异常进程 | KSU/SukiSU：管理器开「隐藏 SELinux 修改」并重打镜像；APatch/FolkPatch：加载 NoHello.kpm / SELinux_Hook.kpm | 审计日志补丁类内核方案、PathMask procguard、更新管理器到最新 CI | 双开/容器会让该族失效但不算解决；`enforcing` 文件读不到是正常状态，不是命中 |
| **Hook / 注入** | Zygisk detected、Found LSPHook Framework、[Hook] Suspicious library injection、Evil Module/Service、内联 Hook、JIT缓存注入签名 | 取消检测器的 Xposed/Zygisk 作用域；停用对应模块后重启 | 升级 Zygisk-Next / LSPosed 到最新；清理 `/data/local/tmp` 下 `sandhook*`、`pumpcin*`、`shamiko`、`suidaemon` 残留 | Zygisk 实现模块开「链接器功能 + 匿名内存」；`/dev/binderfs` 条目数 >3 是最易误报的一条 |
| **侧信道 / 免解** | Abnormal Environment、发现APatch 的鉴权密钥、Found ksu/免解设备、KernelSU loop device、内核私有接口探针、seccomp | 更新管理器/内核 CI 并重新修补（LKM/GKI） | APatch：加载 NoHello.kpm 并把检测器加入排除列表；换官方内核 | 免解（越狱）模式不建议用；这类条目不稳，同版本也可能一报一不报 |
| **/data/local/tmp 族** | Futile hide / 1 / 2 / 04 / 2222、Suspicious Surroundings (a)(b)(c)、tmp denied、临时目录权限/inode/归属/时间戳 | `rm -rf /data/local/tmp` → 重启 | `chmod 771`、`chown shell:shell`；inode 偏高用 Inode-Hijacker | 用 Inode-Hijacker 后若 scrcpy 投屏失效：`restorecon -RF /data/local/tmp` |
| **文件残留** | 异常文件、MT2/异常文件、Root残留、数据残留、系统镜像残留、异常sh文件 | 按条目详情里给出的**具体路径**删除 | 删 `/storage/emulated/0/Android/data/<包名>` 类外挂残留；MT 管理器改 MT2 路径 | 只删详情点名的路径；`/proc` `/sys` `/dev` `/system` 不是删除对象 |
| **调试 / 开发者选项** | USB 调试已开启、ADB调试检测、fdinfo mnt 采样异常、调试器已连接 | `settings put global adb_enabled 0`，关闭无线调试 | 用 ADB-Trace-Cleaner 清痕迹 | 长期开 adb 会连带 fdinfo 类条目 |
| **内核 / ROM 特征** | 第三方内核、第三方ROM、Tampered kernel、ROM detected、LineageOS detection、内核版本欺骗 | 还原官方 boot / ROM；SUSFS 伪装内核名（启动阶段选 `post-fs-data`） | 自编译 `-Dirty` 重新编译干净版本 | 原厂系统 + LKM 模式出现即为误报；三方 ROM 特征无法靠模块完全消除 |
| **时钟 / 变速** | 时钟源一致性、内核时钟交叉验证、开机/进程启动时刻一致性 | 关闭变速、时间 Hook 与虚拟容器，恢复自动时间 | 排查时钟类内核模块 | 差值需持续存在才算，瞬时抖动不算 |
| **模拟器 / 容器** | 设备为模拟器、检测运行环境可疑/容器/多开、UID Namespace mismatch、PID namespace | 退出双开/云手机/虚拟容器，正常安装路径重装检测器 | 卸载重装检测器；避免"无 SIM + 满电 + 充电"状态测试 | 不要对检测器本身双开 |
| **硬件 / 传感器** | CPU/GPU/Platform 三向验证、温度传感器指纹、热区计数、输入设备检测 | 卸载硬件伪装/改机/温控调度模块 | 恢复官方内核与驱动属性 | 同 SoC 不同机型频率表、传感器布局本就不同，单点差异不算异常 |

## 互相牵制的几组（改前先想清楚）

- **Vold 隔离 ↔ Miscellaneous Check(3)**（春秋）：开 HMA 的 Vold appdata 隔离可能压掉 Check(3)，但会写 `persist.sys.vold_app_data_isolation_enabled` 从而触发「Vold隔离已开启」。二者只能选更优先的一条；关掉后残留用 `resetprop -p --delete persist.sys.vold_app_data_isolation_enabled` 再重启。
- **隐藏安装来源 ↔ 隐藏应用列表类**：`hideInstallationSource` 开着容易被判"隐藏应用列表已生效"，关掉又少了一层伪装；对检测器这一侧关掉即可，不必全局关。
- **「仅还原挂载」↔「内核级卸载模块」**：Zygisk 实现模块与 root 管理器两边同时开会互相打架，只留一个。
- **SUSFS / PathMask 隐藏本身**会引入新的路径矛盾项（隐藏路径可见性、路径证据互斥），是"用一个问题换另一个问题"，按详情取舍。
- **双开 / 容器**能让某些 Root 条目消失，但那只是观测面被切断，不算解决，且会触发容器类条目。

## 能力清单（谁负责什么，别装重复的）

从零搭整套隐藏（选哪一层装什么、档位、顺序）看 `hide-from-zero.md`；这里是修复时按族点名要换/要装的模块。

- 密钥模块：OhMyKeymint（当前首选）/ TEESimulator-RS（+ Tricky-addon-Enhanced 提供 WebUI）。原版 TrickyStore 已落后，不建议。
- Zygisk 实现：Zygisk-Next（首选，已内置挂载卸载/隐藏，**不要再装 Shamiko**）。要开「Zygisk 连接器」「匿名内存」；FOSS 备选 NeoZygisk / ReZygisk。同层只留一个。
- 元模块：NoMount（部分管理器自带）/ Hybrid-Mount。与 Zygisk-Next 内置卸载二选一；路径隐藏用 LKM-PathMask（不专注环境隐藏，慎用）。
- 侧信道补丁：fgetpriority（压 getpriority 侧信道与「隐藏应用列表生效2」）。
- 应用隐藏：HMA-OSS（Zygisk / Xposed 双版本）。
- KernelPatch 系隐藏：NoHello.kpm（防侧信道）、SELinux_Hook.kpm / selinux_maf_fork（SELinux）。
- 辅助工具：Inode-Hijacker（tmp inode）、ADB-Trace-Cleaner（调试痕迹）、FuseFixer（共享存储读取盲区）。

## 排查顺序（拿不准时照这个）

1. 重启并等 20 秒–5 分钟再测，排除瞬时/未收敛。
2. 最小集：只留 root 管理器 + Zygisk 实现模块，重启扫描，看命中是否还在。
3. 二分：每次只启用一个模块 → 重启 → 复扫。
4. 挂载类先动（元模块、仅还原挂载、SUSFS/PathMask）。
5. 密钥/TEE 类改完必须重启。
6. 仍不过：整理模块列表、Xposed 作用域、命中条目的"检测依据"原文，按 `device-playbook.md` §6 提交。
