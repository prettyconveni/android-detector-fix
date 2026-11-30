# Maple 检测条目索引（基线 2.6.0）

Maple 的做法是**一族多条合并上报**，所以按"族"处理：同族动作一次做完，条目会成批消失。
重要前提：**界面上看不到某条 ≠ 已通过**，只表示这次没取到可比对的数据；Ultra 模式（日常 299 / 游戏 379 项）里有基础模式不扫的条目。

| 族（含同族别名） | 判据要点 | 动作 | 备注 |
|---|---|---|---|
| **Root权限/SELinux修改**、SELinux状态/策略/上下文检测、Policy序列号、SELinux脏策略 | app 预加载阶段核对自身 context、策略视图与内核回填是否自洽 | KSU/SukiSU：更新管理器+内核/LKM 到最新 CI，开「隐藏 SELinux 修改」，重打镜像重启；APatch/FolkPatch：NoHello.kpm + selinux_hook / selinux_maf_fork；Magisk：需内核审计/策略伪装或 KPM | Magisk 只换管理器无效；enforce 读不到是正常状态 |
| **检测到KernelSU特征**（含 KernelSU检测/原生接口/活动LKM/内核与SELinux标记） | 6 组子判据（侧信道、策略视图、策略状态、运行环境、进程基线、存储布局） | ① 把 Maple 加入隐藏列表直接切断观测面；② 管理器与内核/LKM 更新到最新 CI 重启 | 卸载管理器、不给 Maple root 都不改变判据；任一子判据命中即严重 |
| **KernelSU免解/越狱**（Late-load脚本环境、越狱持久化工件、Metamodule挂载、Magica启动事务窗口/瞬时进程） | 免解加载脚本环境、持久化产物、扩展挂载来源是否自洽 | 关掉免解加载，清残留脚本与挂载，回官方内核/boot 后重启 | 不建议越狱模式；Magica 相关是瞬时项，多次扫描结果会变 |
| **Root/SU路径检测**、运行中su进程、运行中Root/外挂进程、Root进程检测、可见内核外挂运行态 | 经典落点存在性+执行位；进程身份四视图互校；上下文是否 Root 域 | 删多余 su 二进制与执行位；停外挂守护进程；**别给 Maple root** | iQOO/vivo 的 `/apex/com.android.virt/bin/su` 属误报点；新机型常见"看不到 Root 进程"属正常 |
| **隐藏路径可见性**、路径存在性三路核对、路径证据互斥、Java与Native路径视图分歧、proc读取双路核对 | 元数据说存在但打开说没有、父目录列表里没有 | 真存在→卸载工具清残留；矛盾→停 PathMask / SusFS 路径伪装 / 文件 API Hook 后重启 | — |
| **内核setresuid行为探针**、内核私有接口探针、JIT缓存注入签名 | 内核/运行时行为（不看文件与字符串） | 卸载改内核行为的 SusFS/Root 内核模块，回官方内核 | 文件与字符串层面的隐藏对这类无效 |
| **TEE伪装模块（Ultra）**、TEE密钥有效性、TEE证明不可用、Android Key Attestation、Attestation链结构、证明链根与实现级别、密钥绑定与随机挑战、TEE授权标签、KeyUsage/KeyPurpose、签名算法一致性、KeyMint占位层级/回滚抵抗 | 证书链与密钥、challenge、标签、安全级别自洽性 | 装 TEESimulator-MapleSU 并导入 keybox + target；或换 TEESimulator-RS / OhMyKeymint 并正确配置 keybox、补丁、boot hash，一次只动一个，重启复测 | 证明生成超时放宽到 20 秒；同一次开机内结果应稳定，抖动多半是 Keystore Hook |
| **TEE RootOfTrust / Bootloader状态 / OEM解锁 / Bootloader属性 / 启动状态异常** | 启动状态属性 + 证明里的信任根交叉 | 真解锁→密钥模块 + Maple 进 target，或恢复官方固件回锁；属性残留→`resetprop -n ro.secureboot.lockstate locked`，或卸改机模块 | 回锁不可逆，先确认分区原厂 |
| **安全补丁级别族**（Attested/Vendor补丁、补丁年限、TEE密钥创建时间） | 证明里的补丁级别 vs 运行时属性 | 在 `/data/adb/tricky_store/security_patch.txt` 写与系统一致的日期，或删掉该文件；恢复真实属性 | 国内定制 ROM 构建时间本就与补丁时间不同，先重测 |
| **Boot哈希一致性** | boot 摘要 vs 证明里的摘要 | 密钥模块插件（TA）写正确 hash；真解锁 hash 常为全 0，从可信设备取值 | 不要跨固件版本套用 |
| **证书吊销（CRL）** | 末级证书序列号在吊销列表 | 换合法未吊销 keybox；或恢复官方固件+未解锁链 | 无 GMS/内网环境该项不显示 |
| **AOSP密钥 / 证明链根** | 根是否测试根 / 与安全级别是否指向同一来源 | 换基于正式根的密钥模块并配 keybox；或回官方固件 | 本身软件证明（无 TEE）模块无法解决 |
| **检测到设备Soter服务异常 / TEE环境不可信(Soter)** | Soter 服务可达性、密钥准备、签名结果；服务程序与属性四象限 | TEESimulator-MapleSU 开「Soter 兼容」（不必开 Soter 证书链）后重启；或 SusFS/PathMask 隐藏路径 + HMA 隐藏 `com.tencent.soter.soterserver` | 多模块同时接管 Soter 会冲突 |
| **Widevine设备ID / Widevine与TEE交叉 / StrongBox能力 / Knox Warranty** | DRM 设备 ID、安全级别、硬件安全单元声明 | 恢复官方 DRM/TEE/固件 | L3 本身不算异常；Knox 位不可逆 |
| **Root挂载 / Bind Mount / Overlay / Cacerts / 系统分区RW / 隐藏Bind-Mounts / 隐藏系统挂载** | 挂载来源是否为注入框架、系统分区是否被改写/重挂、证书目录是否被替换 | 卸产生挂载的模块 → 恢复被覆盖文件 → 重启；或 Zygisk「仅还原挂载」/换元模块（Hybrid-Mount、NoMount） | 原厂 OEM Overlay、APEX、EROFS、dm 不是 Root 证据 |
| **挂载设备一致性 / 挂载ID一致性 / FD挂载可见性 / 映射设备可见性** | 同一事实的多路交叉（设备号、挂载 id、fd、mmap） | 停挂载隐藏（SusFS / PathMask / 元模块隐藏挂载）后重启；确定某模块→按详情路径卸 | APEX loop、overlay 设备号、`/dmabuf:` 伪路径属正常 |
| **挂载表漂移 / 运行时挂载变化 / 挂载命名空间漂移** | 运行期挂载视图或 namespace 被改 | 模块挂载时机改到 `post-fs-data`，或「仅还原挂载」；系统自身挂载等 20 秒–5 分钟再测 | 单一计数不单独判定 |
| **Magic Mount / Mount loophole / Mount命名空间 / PID命名空间嵌套 / 用户命名空间映射 / 根目录重定向** | 系统分区挂载痕迹、namespace 与身份映射、根目录重定向 | Zygisk「仅还原挂载」或换元模块；退出双开/云手机 | mount_namespace 多数只给信息 |
| **Frida族**（文件/进程/端口扫描/主动探测/协议探针） | 文件与进程名 vs 内存映射、监听端口与回环连接 | 停 frida-server，移除 Gadget 与脚本，取消对 Maple 注入后重启 | 只开调试端口会命中端口类 |
| **Xposed/LSPosed族**（Class加载、XposedBridge字段、作用域、数据目录、运行时残留、OAT/ODEX工件、模块元数据） | 框架注入类/字段/调用栈、模块元信息 | 从作用域取消 Maple，停模块重启；OAT/ODEX 残留→卸载重装 Maple；要保留模块→隐藏模块信息 | 运行时残留只认明确模块名/包名 |
| **Zygisk/Riru族**（环境、模块注入、线程、进程、守护进程、Namespace、SELinux 上下文） | 环境变量、进程名、线程名、受限路径库、跟踪状态、守护进程 | 关 Zygisk/Riru 或取消 Maple 作用域；升级 Zygisk-Next | — |
| **Hook 库族**（Substrate、ShadowHook/Dobby、Hook库枚举、Inline Hook、SMAPS内联钩子、Hook回调、ECA H3） | 镜像列表与内存视图、函数入口字节、异常可执行区 | 停对 Maple 生效的 Hook 模块（SandHook/Dobby/ShadowHook/Pine/YAHFA）后重启 | — |
| **Native注入族**（映像归因、匿名执行、匿名RWX、内存注入结论、Memfd/JIT、Deleted映射、ART JIT deleted memfd、隔离进程ART差分、ART代码页磁盘校验、关键Native代码页完整性） | 内存映射与磁盘代码页一一对应；主进程与隔离进程视图一致 | 停所有注入/Hook/变速/调试模块后重启；系统代码页被改→回官方 ROM；Maple 自身工件→重装官方 APK | 普通 JIT cache、`(deleted)` APK 映射属正常 |
| **信号处理器族**（完整性、异常处理器归属、反调试、调试器检测、Java调试器状态、TracerPid） | 信号处理入口是否落在匿名可执行区、调试器状态 | 退调试器（AS/LLDB/ptrace/Frida）与崩溃拦截模块后重启 | 日志里的异常处理字样不影响判定 |
| **Binder调用路径一致性** | 多路协议版本持续分歧 | 停 Keystore/TEE 的 Binder 拦截、ioctl Hook、服务代理，恢复官方服务 | — |
| **运行时环境变量 / 动态库路径 / Linker 族** | 环境变量指向 Root/注入目录、链接器桥接符号 | 移除注入启动器、终端包装脚本、环境变量模块；从桌面正常启动 Maple | — |
| **应用签名自校验 / 可调试标志 / 安装来源 / APK安装路径 / 自身APK映射 / 自身native库/宿主进程** | 签名者、debuggable、安装来源、包与库映射位置、宿主进程 | 卸载修改版，装正式 Release；退出容器/分身；自编译 debug 版属预期 | 只给单签名摘要，不做在线校验 |
| **风险应用 / 隐藏工具 / Root管理器 / Hook框架应用 / 虚拟框架 / 三方环境工具 / 隐藏Manager** | 已安装应用清册与内置清单逐项对应；某应用缺失或版本不符 | 只留必要工具，其余卸载；保留则用 HMA-OSS 对 Maple 隐藏 | 隐藏范围别带输入法/无障碍/商店 |
| **系统组件可见性交叉** | 设置里记录的输入法/无障碍应用在包列表里查不到 | 取消对「输入法/无障碍」预设的隐藏，或把 Maple 移出隐藏作用域 | 这是隐藏范围过宽最直接的表现 |
| **包可见性双路核对 / PM交叉方法检测** | 已知 Root 管理器包多路查询不自洽 | 停 HMA / 包列表过滤 / 容器 / PackageManager Hook 后重启 | — |
| **无障碍 / 开发者选项 / ADB调试 / ADB端点主动探测** | 已启用无障碍数量与特征、调试开关、调试通道可达 | 关自动化无障碍服务；`settings put global adb_enabled 0` 并关无线调试；长期开启用 ADB-Trace-Cleaner | 属用户配置信号，单列低风险 |
| **临时目录族**（权限/inode/归属/时间戳） | tmp 权限、inode、属主属组、时间戳自洽 | `chmod 771`；`chown shell:shell`；inode 高→Inode-Hijacker 或出厂（f2fs 上天然偏高，仅参考）；时间戳→删残留后重启 | 不要用脚本回改时间 |
| **外挂/Root工具路径清单 / 异常文件 / MT2 / 残留** | 内置高危路径清单逐条核对 | 按详情给出的具体路径删；MT2 改路径后删旧目录 | 系统路径只是读取对象 |
| **异常sh / 外置存储脚本 / 零宽扫盘应用 / 黑名单包名目录 / 黑名单目录隐藏应用** | 共享存储里的脚本、黑名单目录、隐藏应用目录 | 按详情删；`/storage/emulated/0/Android/data/<包名>` 类多是外挂/多开残留 | `.sh` 本身不证明恶意 |
| **系统镜像残留（Ultra）** | 共享存储出现 boot 镜像、刷机备份、异常 xml | 按详情路径确认来源后删 | 长期放共享存储既占空间也易判 |
| **系统异常可执行文件 / 调度温控模块 / 内核外挂驱动 / 内核模块（残留）** | 系统预置位置出现非常规可执行、调度温控配置来源、已加载内核模块 | 卸对应模块、恢复官方分区文件；官改包 `adb`/`fastboot`→刷官方或用 LKM-PathMask 隐藏 | `/proc/modules` 读不到时无结论 |
| **终端环境痕迹 / PTY节点归属** | pty 节点属主与上下文是否带 Root 框架特征 | 关常驻 root 终端/调试会话后重启 | 应用自开 pty 正常 |
| **进程Cgroup / 容器多开 / 进程身份四元组 / 数据目录归属** | cgroup 标记、身份凭据、数据目录位置、嵌套 namespace | 退双开/云手机/容器，卸载副本后从可信渠道重装 | — |
| **Vold隔离属性 / 日志缓冲区属性 / 核心平台API策略 / 隐藏方案属性** | 四项持久化配置是否与属性来源自洽 | Vold：关 HMA 隔离，残留 `resetprop -p --delete persist.sys.vold_app_data_isolation_enabled`；日志：删写属性的脚本；隐藏方案属性：卸对应路径隐藏脚本 | `persist.logd.size*` 值为空属正常 |
| **模拟器族**（属性、路径、GPU、CPU、虚拟框架） | 模拟器/虚拟化运行时痕迹 + 电量/SIM 参考 | 真机：停硬件伪装、云手机、容器模块，恢复官方属性与内核驱动 | 无 SIM + 满电 + 充电也可能像模拟器 |
| **构建指纹族**（完整性、分区一致性、Fingerprint交叉/分量） | 指纹分段结构、分区姿态段、分量交叉 | 卸改机/PIF/属性模块，恢复官方属性；清 `system.prop` 里的残留 | 小米 vendor 段 `mivendor_<soc>_cn` 属正常 |
| **机型伪装 / 免解机型Prop交叉 / OemPropertyConsistency / 属性一致性 / 属性上下文目录枚举** | 厂商专属属性是否该有则有、不该有则无 | 移属性过滤与改机模块，恢复真实属性 | 三方 ROM 属性缺失只能等 ROM 修 |
| **8项属性双源核对 / Build.TAGS交叉 / 启动参数原始值 / 内核启动安全上下文** | 同一属性四个独立来源交叉；启动参数是否出现解锁/宽容/校验关闭 | 停改机/PIF/resetprop 模块，恢复官方属性与启动分区后重启 | — |
| **Play Integrity Fix残留** | 属性来源里带伪装方案启用标记 | 卸载模块并清 `system.prop` 与 `service.d` 脚本后重启 | — |
| **属性区上下文 / 可读性核对** | 属性来源上下文名带伪装/隐藏标记 | 卸创建自定义属性区的模块后重启 | 原厂 `vendor_socket_hook_prop` 属正常 |
| **自定义ROM / 内核版本 / 内核构建特征 / 三方内核** | 系统与机型特征命中三方名单 | 回官方 ROM 与内核；或 SUSFS 隐藏内核名（本身可能引入新条目） | `-dirty` 重编干净版 |
| **Netlink查询策略** | 普通应用能否拿到别人的连接信息 | 恢复官方内核/SELinux 策略；停放开该接口的隐藏方案 | 原厂本来就会拒绝，属正常 |
| **进程防护视图一致性** | 状态视图/策略视图/属性来源三路限制是否一致 | 停 `/proc` 过滤、文件 API Hook、针对 Maple 的隐藏模块后重启 | — |
| **Zygote补充GID** | 附加组里应用专属组是否还在 | 取消隐藏模块对 Maple 的「限制 zygote 权限 / SHARED USER GID / APP ZYGOTE GID」 | Android 14+ 本来就没 GID 3009 |
| **OBB路径视图一致性** | 自身 OBB 路径多路读取矛盾 | 停针对扫描/文件读取的隐藏模块 | — |
| **时钟族**（时钟源一致性、内核时钟交叉、开机/进程启动时刻） | 多路时间读数差值是否长期不收敛 | 关变速、时间 Hook、虚拟容器，恢复自动时间后重启 | 瞬时抖动不算 |
| **硬件族**（CPU/GPU/Platform 三向、CPU+GPU交叉、芯片身份、sysfs交叉、Vulkan物理GPU、GPU Driver） | 属性、驱动节点、图形接口、CPU 拓扑是否互相矛盾 | 停改机/KPM 文件覆盖/硬件伪装，恢复官方内核驱动属性 | 同 SoC 不同机型频率表本就不同 |
| **传感器/容量族**（CPU频率、拓扑、内存、存储、温度指纹、热区计数/读取、电源、输入设备） | 频率表拓扑、容量与机型、热区、虚拟输入设备 | 卸硬件伪装与温控调度模块；关虚拟输入工具的无障碍/注入 | 海外版传感器布局不同，单点差异正常 |

## Maple 专属提醒

- 隐藏范围过宽会直接触发「系统组件可见性交叉」：只隐藏真正需要隐藏的应用。
- 属性 / 补丁 / boot hash 类改完**必须重启**；同一次开机内这些结论应稳定。
- `TEE伪装模块` 只有 Ultra 模式扫；用户看不到不代表没命中。
- 提交问题时要给「检测依据」原文，不要只发"检测到第三方"。
