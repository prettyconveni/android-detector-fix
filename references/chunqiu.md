# 春秋检测条目索引（基线 4.6.3 / Build 76）

检索方式：`Grep` 条目关键词即可。`判据` 用于快速判断是不是误报或环境固有差异，`解决` 是可直接执行的动作。动作的族归属见 `fix-matrix.md`。

## 一、属性 / 构建 / 文本配置

| 条目 | 判据要点 | 解决 | 备注 |
|---|---|---|---|
| Bootloader unlock / 解锁属性 | 读 `ro.boot.flash.locked`、`verifiedbootstate`、`vbmeta.device_state` | 真解锁：密钥模块 + 把检测器加入 `target.txt`（实时生效）；假回锁/免解/自签通常不命中 | iQOO/Vivo 橘子 5 不报、6 报 |
| 启动状态异常 | verified boot 状态与预期比对 | 密钥模块(-v307) + TS 插件 v5.0-beta1 → 关「内核级卸载模块」→ Zygisk「仅还原挂载」→ 冻结手机管家 → 属性脚本进 `/data/adb/service.d/` | — |
| avb校验异常 avb=2.0 | `ro.boot.vbmeta.avb_version` 被写成 2.0 | 在 `/data/adb/modules` 搜 `avb_version`，改 `.sh` / `system.prop` 里的值或注释；`service.d/hash.sh` 里改成 `1.3` | `resetprop` 只改内存，重启失效 |
| USB 调试已开启 | adbd/adbroot SELinux 规则族 | `su -c settings put global adb_enabled 0`，可写 service.d 开机执行 | 与 fdinfo mnt 采样是不同判据 |
| 第三方内核 / 第三方ROM | 内核版本命中名单 / 带 `-Dirty` | SUSFS 伪装内核名 | 原厂+LKM 命中即误报 |
| Tampered kernel / 伪装内核 | `uname` 与名单/基线比对 | SUSFS 隐藏内核名，启动阶段选 `post-fs-data`；或还原原厂 boot | — |
| 检测到内核版本欺骗 | `uname(2)`、`uname -r`、`/proc/version` 三路 release 不一致 | SUSFS 伪装版本 | — |
| Property Modified（数字=修改处数） | `/dev/__properties__/` 属性区空洞 | `shamiko_Plus.sh` 放 `service.d/`（`resetprop -n` 早期写属性，勿持久化） | 持久化反而造新空洞 |
| Found property | `persist.logd.size*` 被设为非空 | 执行文档给的清理 sh | 部分模块会写这几个属性 |
| ROM detected / (a) | 机型/ROM 名单；`vendor_sepolicy` 含 `hal_lineage`、`.aospa` | 自行伪装或换 ROM | (a) 无方案 |
| Vold隔离已开启 | `persist.sys.vold_app_data_isolation_enabled` | 关 HMA 的 Vold app data 隔离；残留用 `resetprop -p --delete` 后重启 | 与 Misc Check(3) 互相牵制 |
| Miscellaneous Check(a) | `dalvik.vm.dex2oat-flags` 被改 | 换/更新 LSPosed | — |
| Miscellaneous Check(2) | 机型/设备篡改 | 排查改机模块 | — |
| Miscellaneous Check(3) | 改机 / 隔离 | 开 HMA Vold 隔离可能压掉本项，但会触发 Vold 条目 | 二选一 |
| GMS 被屏蔽 | `oplus_google_cn_gms_features.xml`、`/system/bin/gmsc`、`persist.sys.pihooks.*` | 检查是否隐藏了 Google 服务组件；排查 ROM | — |
| 检测失败 | 检测没跑完，不是命中 | 重试或忽略 | — |
| LineageOS detection | 大量 Lineage 属性 | SUSFS 隐藏特征 | — |
| [hook]Resetprop modified | resetprop 动态改写属性 | 未知 | — |
| 第三方ROM（2） | 第二组 ROM 特征 | 未知 | — |

## 二、挂载视图与文件系统

| 条目 | 判据要点 | 解决 | 备注 |
|---|---|---|---|
| 挂载间隙 | 挂载组 ID 不连续 / peer-group 表不一致 | Magisk 系换 Magisk Alpha；KSU/APatch 换元模块或更新管理器 | 少数 ROM 原生有此现象，可忽略 |
| mountinfo | 早期快照 vs 运行期视图不一致 | 开机后等 20 秒–5 分钟再测；仍报再查挂载模块 | 小米高占用时常见 |
| 异常挂载 / 挂载视图不一致 | `/proc/self/exe` 与 mountinfo 矛盾；appzygote 视图不一致 | 换元模块（Hybrid-Mount） | — |
| Mount Detector(n) | 挂载表扫描（多数条目待补充） | (7)：NoMount 元模块，或关掉改系统的模块 | — |
| 挂载异常(X) | 详情给 `/dev/block/...`、overlay、模块名 | LKM：PathMask 隐藏该路径并热重载；GKI+SUSFS：SUSFS 写隐藏路径；overlay → 换元模块；确定是某模块 → 卸载 | — |
| /data/local/tmp 元数据族（Futile hide / 1 / 2 / 04 / 2222） | 目录时间戳/inode/属主/权限异常 | `su -c rm -rf /data/local/tmp` → 重启 → 再修属主/inode/权限 | 处理手段与 Suspicious Surroundings 相同 |
| Inconsistent mount（debug_ramdisk） | `/proc/self/exe` 与 `statfs` 类型不符 | `su -c umount /debug_ramdisk` | 3.4 已修一部分误报 |
| Magic Mount / Mount loophole | 模块对系统分区的 magic mount 痕迹 | Zygisk「仅还原挂载」+ 排除列表；或换元模块 | — |
| /data/local/tmp denied | 该目录不可访问 | 删目录重启，再按新出现条目处理 | — |
| MT管理器（MT2）/异常文件 | `/storage/emulated/0/MT2/`、boot.img、异常 `.xml` | MT 管理器里改 MT2 路径并删旧目录 | — |
| 异常文件 | `/dev`、`/data`、`/data/local/tmp`、`/storage` 高危名 | 按详情里的**具体路径**删（列表见原文附录 B） | 别删 `/proc` `/sys` `/system` |
| Suspicious Surroundings (a) | tmp 属组不是 shell | `su -c chown shell:shell /data/local/tmp` | — |
| Suspicious Surroundings (b) | tmp inode > 10000 | 出厂 / 内核级把 inode 伪装 <1000 / Inode-Hijacker | 用完投屏坏了：`restorecon -RF /data/local/tmp` |
| Suspicious Surroundings (c) | tmp 权限不是 771 | `su -c chmod 771 /data/local/tmp` | — |
| Looper fd 图异常 | 本进程 fd 图与预期不符 | 老内核可能出现，未知 | — |
| fdinfo mnt 采样异常(c) | `/proc/*/fdinfo` 的 mnt_id 抽样 | 大概率 USB 调试痕迹：用「调试痕迹消除」脚本 | 小概率误报 |
| /dev/cpuset/AppOpt | 线程/调度模块挂载特征 | 卸载对应线程模块 | — |
| /system/bin/fastboot、/system/bin/adb | 异常可执行文件（官改包常见） | 刷回官方包，或 PathMask 隐藏 | — |

## 三、进程 / 命名空间 / 权限

| 条目 | 判据要点 | 解决 | 备注 |
|---|---|---|---|
| 本进程 Root 权限异常 | 待补充 | 按 SELinux/Root 族动作 | — |
| 异常进程0000（pid） | cgroup + PPID 聚类，逐 tgid 各报一条 | 安全补丁到 2026/01/01 可降低（无法根除）；用 `ps -ef` 按 pid 反查；lspd / Tricky-Store 守护进程常见 | 双开可让它失效但不算解决；有误报 |
| Zygote 存在异常 | 本进程 GID 3009（AID_READPROC）缺失 | 文档给的开关是 HMA「限制 zygote 权限」里的 INET_GID；但该开关可选项不含 3009，致因未确认 | 侧信道类，先重测 |
| zygote test(1) / App Zygote 分叉顺序 | Zygisk 早于 app-zygote 注入的残留 | Zygisk 开「链接器功能 + 匿名内存」、排除策略「仅还原挂载」 | 不稳定，可直接重测 |
| OBB 目录存在异常 | 自身 OBB 路径多路只读视图不一致 | 按误报处理；对检测器开「限制 zygote 权限」除 INET_GID 外全开 | — |
| 设备为模拟器 | goldfish/qemu 特征 + 电量/SIM 参考 | 卸载重装检测器；避免"无 SIM + 满电 + 充电"下测试 | — |
| 检测运行环境可疑 / 容器 / 多开 | `/proc/self/cgroup` 不匹配 `uid_/pid_` 格式 | 卸载重装检测器；不要双开它 | — |
| 环境伪造 | 审计日志补丁内核方案 / 属性伪装模块残留 | 卸载审计补丁模块；清 `pihooks`/`pixelprops`/`spoof` 属性后定位模块 | 旧 4 系内核可能误报 |
| UID Namespace mismatch | 同 UID 下 namespace 视图不一致 | 检查隐藏框架对 namespace 的改动；换/更新元模块 | — |
| Mount / PID namespace anomaly | namespace 视图异常 | 同挂载族动作 | — |

## 四、内核接口 / 反调试

| 条目 | 判据要点 | 解决 | 备注 |
|---|---|---|---|
| 调试器已连接 | 待补充 | 退出调试器 / 停注入 | — |
| 调试环境可能是免解锁设备 | `/proc` 三路不一致、dumpable=1/2 | 建议换正常解锁/回锁方案 | — |
| 发现动态插桩组件 | Frida 类运行时 | 停 `frida-server`、移除 gadget 与脚本 | — |
| Found ksu/免解设备 | `getppid()>5000` 或 `Seccomp: 0`（本地判定） | 不建议免解模式，文档未给方案；正常 LKM/GKI 下应更新管理器重修补 | `pm hide`、bind 空 `/data/adb` 都改变不了这条 |
| KernelSU loop device | `/proc/fs/jbd2` 的 `loop*-8` + `/proc/fs/ext4` 同时命中 | 更新管理器重修补；或关/换元模块 | — |
| kernelsu detected | KSU 特征 | 管理器更新到最新 CI | — |
| 找到 FolkPatch/APatch、发现 APKey_Hide | 待补充 | 更新 APatch + NoHello.kpm | — |
| Suspicious Surroundings（APatch） | 环境类异常 | 更新 APatch 并加载 NoHello.kpm | — |
| seccomp过滤已开启 | seccomp 状态 | 用 UID- 项目构建模块刷入 | — |
| 普通应用 NETLINK 策略失效 / Netlink socket anomaly | AF_NETLINK 行为异常 | SELinux/内核侧，按 SELinux 族动作 | — |
| Found LSPHook Framework | LSPosed/LSPatch 痕迹 | 找到改坏它的 xp 模块并卸载/更换 LSP | — |

## 五、二进制 / 内存映射

| 条目 | 判据要点 | 解决 | 备注 |
|---|---|---|---|
| Malicious Hook / Critical libc inline hook / Evil Module | 段 CRC 不符、前 16 字节被改、指针不在 libart 映射 | 停对检测器的注入与内联 Hook 模块 | — |
| Evil Service | `/dev/binderfs`、fd、`/proc/net/unix` 命中 shamiko/sui/sandhook/pumpcin 等 | 清 `/data/local/tmp` 下 `sandhook*`、`pumpcin*`、`shamiko`、`suidaemon` 残留后重启复扫 | 判"残留物证"不是"服务在跑"；binderfs 条目数 >3 最易误报 |
| [Hook] Suspicious library injection | zygisk/riru/xposed 特征 | 自行排查（因素过多） | — |
| Native Bridge detected | `NativeBridgeError()` 为 true | 关模拟器/跨架构桥 | — |
| Zygisk detected | 匿名可执行映射、模块入口 | 关 Magisk 自带 zygisk；升级 Zygisk-Next | — |
| Zygisk detector(2) | `[stack]` 末 1000 字节含 `MAGISK_INJ_1` | 同 Zygisk 族 | 不稳定 |
| LSPosed Detected(%1$d) | 待补充 | 取消检测器作用域 | — |
| 内存异常 | framework.jar inode、argv 残留、odex 里 dex2oat 参数 | 清检测器数据；仍报就提交 `getprop dalvik.vm.dex2oat-flags` 与模块列表 | — |
| Dirty Device(a) | sdcard 下名字含 `sh` 的目录/文件、外挂驱动 | 删掉后重启再测 | 就是"检测到外挂文件" |
| zygote check(%1$d) | ctime/mnt tmpfs/mountinfo id 缺口按位上报 | 不稳定项，重测 | — |

## 六、SELinux / AVC / 审计

| 条目 | 判据要点 | 解决 | 备注 |
|---|---|---|---|
| Abnormal Environment(k) | 环境类 | 更新最新 CI 管理器 | — |
| 检测SELinux Policy时发现可疑问题 / 检测到ROOT权限 | app_zygote 直接读写 raw selinuxfs、控制组对照、status/access 读数一致性 | KSU/SukiSU 开「隐藏 SELinux 修改」并重打镜像/重新免解；APatch 加载 SELinux_Hook.kpm；Magisk 需 KPM 方案（KPatch-Next-EXP / KPM-Manager） | Magisk 原生不支持 KPM，要额外装支持；Build-in KernelPatch 不适用 |
| ROOT进程 | AVC 审计日志 + `attr/current` 交叉 | SusFS 等内核级隐藏；或审计日志补丁内核 | 2025/09/01 安全更新已修（结果不准确） |
| 具有ROOT权限的进程 / 伪装成特权应用的root进程 | `avc: denied` 出现 su/magisk/app 域 | 越狱设备重启一次；不建议越狱模式 | — |
| Current-app-root-domain-trace | untrusted_app 遍历 `/proc` 后翻 AVC 出现 `u:r:ksu:s0` | LKM：PathMask + procguard，或审计补丁；GKI：开「AVC 日志欺骗」；临时：禁用传统 su 支持，测完再开 | — |
| 发现异常模块 | Encore Tweaks 类温控/调度特征 | 卸载相关模块；概率命中，多重启几次 | — |
| 存在模块修改春秋 | 策略/注入/挂载被改痕迹 | 关 IsolPolicy 作用域或卸载；旧版 KSU 开 SELinux 隐藏也算，更新 CI | — |

## 七、Keystore / KeyMint / TEE

| 条目 | 判据要点 | 解决 | 备注 |
|---|---|---|---|
| AOSP密钥 | keybox 用 AOSP 测试根签发 | 换 `/data/adb/tricky_store/keybox.xml`，或用 TS 插件 WebUI 配置 | — |
| Boot Hash不匹配 | `ro.boot.vbmeta.digest` 与基线不符 | 用 Native detector 取正确 hash，密钥模块 + TS 插件写入 | 真解锁常变全 0 |
| 证书已被吊销(CRL) | 序列号命中吊销列表 | 换 keybox | 公开流传的 keybox 多已吊销 |
| 密钥篡改 / 证书链篡改(x) | 标签一致性；`ro.secureboot.lockstate=unlocked` | 换/更新密钥模块并按「模块正确配置」；`resetprop ro.secureboot.lockstate locked` | 128 组最常见 |
| TEE 损坏 | 密钥/证书链不可用 | 密钥模块 + TS 插件，TEE 损坏设备用「生成证书链模式」；`target.txt` 给检测器加 `!` | 改完重启 |
| TEE环境不可信（Soter） | Soter 服务程序 + 服务属性四象限 | SusFS/PathMask 隐藏服务路径 + HMA 隐藏 `com.tencent.soter.soterserver` | PathMask 不专注环境隐藏 |
| TEE 伪造 / (2) | 混合用途密钥、-49 子证书失败 | 换模块（TEESimulator-RS / OhMyKeymint）后重启 | — |
| Tee伪造3 / (2-c) | TS / TEES-RS 模拟 TEE 被识破 | 等模块更新，或搭配 OhMyKeymint | — |
| 找到了 TEESimulator | AES 解密时序差 | 换更好的模拟模块 | — |
| TrickyStore Hook/2 | 证书链与真机 TEE 差异 | 重开/换模块 | 侧信道不稳 |
| FOUND oh my keymint | 混合用途密钥探测 | 更新模块 | — |
| Tampered Attestation Key(X) | 20+ 类标签一致性；详情给标签号 | 26 → 补丁脚本写 `security_patch.txt`；16/31 → 多为误报；18/23/25/27/29/30 → 换模块 | 小米 2026-03 后 26 不 root 也报，忽略 |
| TrustedCert 证书篡改 | TrustedCertificateEntry 字节不等 | 换模块 / 删 `security_patch.txt` | — |
| 发现TrickyStore/类似模块 | 合成链特征 | 换模块；删 `security_patch.txt` | — |
| 密钥证明未完成或链不一致 | 证书链不完整 | 配置密钥模块后复测 | — |

## 八、包管理 / 应用可见性

| 条目 | 判据要点 | 解决 | 备注 |
|---|---|---|---|
| 发现 ROOT 管理器 | Intent / 包可见性探测（`me.bmax.apatch.magica.LAUNCH`、`ksu://`） | 用应用隐藏模块把 root 管理器对检测器隐藏 | 与 Found ksu、SU binary 常同时命中 |
| 风险应用 / Risk apps | `pm list packages` + `/sdcard/Android/data/<包名>` 双通道比对黑名单（含零宽字符归一化） | HMA 黑名单模式 + FuseFixer；只想过这一项：对检测器开「限制 zygote 权限」除 INET_GID 外全开 | `pm hide` 只压包管理器通道，删目录只压目录通道 |
| 隐藏应用列表 | 目录命中风险表但 `pm` 未列出（无风险应用时才展示） | 同风险应用族 | — |
| HMA或许存在 | HMA 服务/包特征可见但应用不可见 | HMA/HMA-OSS 更新到最新；旧版 Scene 用 eBPF 分支项目 | HMA 与 Scene 是两件事 |
| SU binary detected | 常见路径 su 二进制 | iQOO/Vivo：移走 `/apex/com.android.virt/bin/su` 或去执行位；**别给检测器 root** | — |
| 隐藏应用列表生效2 | 安装来源伪装被识破 | 更新 HMA/HMA-OSS；刷 `fgetpriority`；**关掉对检测器的「伪装安装来源」**（`hideInstallationSource=false`） | 本项目最常见的一条，用 `scripts/hma_scope_set.py` 改 |
| 找到了HMA的堆栽处理 | HMA 加载痕迹 | 更新 HMA 频道版本 | — |

## 九、时序 / 页驻留 / 侧信道

| 条目 | 判据要点 | 解决 | 备注 |
|---|---|---|---|
| Abnormal Environment | 懒分配页被换入 / 鉴权时延比值 >2（APatch）；`newfstatat:statx >1.2`（KSU） | KSU 更新管理器并重修补；APatch 加载 NoHello.kpm 并加排除列表；KPatch-Next 升到 0.13.5-2 | 不稳，可能一报一不报 |
| 发现APatch 的鉴权密钥 | syscall 参数页被额外读取（`0→4 kB unexpected read`） | 更新 APatch 到含新鉴权逻辑的版本（关键：无预置 SuperKey + 内核补丁真更新），或试 Aster | 只换 APK 不等于修好；FolkPatch 115032 仍可能命中 |
| Miscellaneous Check(12) | smaps Referenced + MADV_COLD/clear_refs | 实现有问题，直接忽略 | — |

## 十、本地服务 / 终端

| 条目 | 判据要点 | 解决 | 备注 |
|---|---|---|---|
| 检测到Scene端口占用 | Scene 本地端口在监听 | 关 Scene 无障碍；更新到 9.3.1+；或无视 | — |
| Thanox service detected | Thanox 服务 | 用 `hideThanox` xp 模块 | — |
| 终端环境存疑 | pty 痕迹 | 关常驻 root 终端/调试会话 | 应用自开的 pty 属正常 |

## 附：未归类的词条

| 条目 | 判据要点 | 解决 | 备注 |
|---|---|---|---|
| Something wrong | 内部异常/未分类 | 未知 | — |
| 环境存疑1 | 黑名单 + 勾选「输入法」预设时出现 | 取消输入法预设 | — |
| 无效的伪造信息(1) | Widevine 报 L1 但 `openSession` 抛 `NotProvisionedException`、provision 数据长度为 0 | 先用必须 L1 的内容试播：能播就是误报；只能播 SD 再查密钥模块/PIF | L3 设备直接跳过本项 |
| Miscellaneous Check(4/5/6/7/8/9) | 模拟器/虚拟机、改机、三方 ROM | 卸载改机模块后仍报 → 残留/不可逆 | Poco / 三星海外误报 |

附录 A（85 个风险/黑名单包名，含 `com.termux`、`com.tsng.hidemyapplist`、`org.lsposed.manager` 等）与附录 B（68 条高危文件/目录）命中时会**直接把包名或路径列在详情里**，按点名项删除/隐藏即可，不要整表清空。
