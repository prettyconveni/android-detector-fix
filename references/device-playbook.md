# 设备操作手册（adb 侧）

默认流程：先勘察 → 再动手 → 用硬证据验证。所有命令都在**主机**执行，`<serial>` 换成 `adb devices` 里的序列号；多设备时必须带 `-s`。

## §1 环境快照（一次拿全）

```bash
adb devices -l
adb -s <serial> shell "getprop ro.product.model; getprop ro.product.device; getprop ro.build.version.release; getprop ro.build.version.sdk"
adb -s <serial> shell 'su -c id'                                  # context=u:r:ksu:s0 / magisk / su 即已 root
adb -s <serial> shell 'su -c "ls /data/adb/modules"'              # 模块 id 列表
adb -s <serial> shell 'su -c "cat /data/adb/modules/*/module.prop"'  # 名称+版本，判断实现模块/密钥模块/隐藏模块
adb -s <serial> shell "pm list packages -3 | sort"                # 找检测器包名
```

**检测器包名**：春秋 = `com.chunqiunativecheck`（标题「春秋 Native check-Eros」）；Maple = `com.maple.detect`；同类还有 `com.OrangeEnvironment.Detector`、`com.byxiaorun.detector`、`io.liankong.riskdetector`、`com.reveny.nativecheck`。

**从 context 判断 root 管理器**：`u:r:ksu:s0` → KernelSU/SukiSU；`u:r:magisk:s0` 或 `su` 二进位于 `/sbin`、`/debug_ramdisk` → Magisk；APatch 一般表现为 KernelPatch 的 `u:r:apatchd:s0`/`kpatch` 痕迹，配合 `ls /data/adb` 里有无 `kp` 目录判断。

Windows/PowerShell 注意：`adb shell 'su -c "cmd"'` 外层单引号、内层双引号最稳；`|`、`grep` 不要塞进外层双引号里被 pwsh 解析。二进制重定向 `adb exec-out screencap -p > shot.png` 可用；用 `& $adb @('-s',$serial,...)` 传参，别把 `"-s 123"` 拼成一个参数。

## §2 模块与进程操作

```bash
# 安装模块 zip（先 adb push 到 /data/local/tmp，装完立刻删——该目录会被检测）
adb -s <serial> push <mod>.zip /data/local/tmp/<mod>.zip
adb -s <serial> shell 'su -c "ksud module install /data/local/tmp/<mod>.zip"'      # KernelSU / SukiSU
adb -s <serial> shell 'su -c "magisk --install-module /data/local/tmp/<mod>.zip"'  # Magisk / Alpha
adb -s <serial> shell 'su -c "apd module install /data/local/tmp/<mod>.zip"'       # APatch
adb -s <serial> shell 'su -c "rm -f /data/local/tmp/<mod>.zip"'
# Xposed 版模块是 apk：adb install 后要在 LSPosed 里勾作用域，adb 不能代做

# 停用 / 启用模块（立即生效的软开关，重启后定型）
adb -s <serial> shell 'su -c "touch /data/adb/modules/<id>/disable"'
adb -s <serial> shell 'su -c "rm -f /data/adb/modules/<id>/disable"'

# 重启检测器进程（隐藏类配置按进程加载，不重启等于没改）
adb -s <serial> shell "am force-stop <pkg>"
adb -s <serial> shell "monkey -p <pkg> -c android.intent.category.LAUNCHER 1"

# 整机重启：先告知用户，正在通话/游戏时不要执行
adb -s <serial> reboot
```

## §3 HMA-OSS 配置（应用隐藏模块，最容易出错的一环）

**目录**：`/data/misc/hide_my_applist_<随机串>/`（属主 `system:system`，`600`，context `u:object_r:system_data_file:s0`）。

| 文件 | 用途 |
|---|---|
| `config.json` | 全部配置（`scope` 是"目标应用 → 行为"的映射） |
| `filter_count.json` | **钩子计数仪表盘**：每个目标应用的 `packageManagerCount / activityLaunchCount / installerCount / settingsCount / othersCount` |
| `status.json` | `{"workMode":1,"managerUid":...}`，1 = 黑名单模式 |
| `preset_cache_v2.json` | 预设展开结果，只读参考 |

`scope[<pkg>]` 的字段：

- `useWhitelist` — 白名单模式（只可见模板内应用）
- `hideInstallationSource` — 隐藏/伪装安装来源（**就是「伪装安装来源」**，会触发"隐藏应用列表已生效"）
- `hideSystemInstallationSource` — 隐藏系统应用安装来源
- `excludeTargetInstallationSource` — 目标应用自身不参与安装来源处理
- `restrictedZygotePermissions[]` — 要移除的 zygote 补充 GID（注意 `3009 = AID_READPROC`，移除它会命中「Zygote 存在异常」）
- `applyTemplates[]` — 套用的黑/白名单模板（如 `yh黑名单`）
- `applyPresets[]` — 预设：`detector_apps`、`root_apps`、`xposed`、`sus_apps`、`shizuku_dhizuku`、`accessibility_apps`、`custom_rom`
- `applySettingsPresets[]` — 设置项预设：`dev_options`、`input_method`
- `extraAppList[]` / `extraOppositeAppList[]` — 额外隐藏/放行应用

**安全改法**（也可直接用 `scripts/hma_scope_set.py`）：

```bash
adb -s <serial> shell 'su -c "cp -p /data/misc/hide_my_applist_*/config.json /data/misc/hide_my_applist_*/config.json.bak-$(date +%Y%m%d)"'
# 本地改完再推回去（保持 UTF-8 无 BOM、逐字节替换，避免整份重排）
adb -s <serial> push fixed.json /data/local/tmp/fixed.json
adb -s <serial> shell 'su -c "cp /data/local/tmp/fixed.json /data/misc/hide_my_applist_XXX/config.json && chown system:system /data/misc/hide_my_applist_XXX/config.json && chmod 600 /data/misc/hide_my_applist_XXX/config.json && restorecon /data/misc/hide_my_applist_XXX/config.json"'
adb -s <serial> shell 'su -c "rm -f /data/local/tmp/fixed.json"'   # 必须删，tmp 元数据会被检测
```

然后 `am force-stop` 检测器 + `am force-stop org.frknkrc44.hma_oss`（否则管理器进程里的旧配置会在下次保存时把改动写回去），再启动检测器复测。

**验证配置是否真的加载**：看 `filter_count.json` —— `packageManagerCount` 继续增长说明钩子在工作；对应某一路（如 `installerCount`）停止增长，说明那一类钩子已关闭。这是比"看一次 UI 结论"可靠的证据。

## §4 密钥模块配置（TEE / attestation 族）

```bash
/data/adb/tricky_store/keybox.xml          # 密钥箱；换 keybox 前先备份
/data/adb/tricky_store/target.txt          # 一行一个包名；包名加 ! 表示强制处理
/data/adb/tricky_store/security_patch.txt  # 与系统一致的补丁日期；直接删掉最省事
```

- 把检测器加入 `target.txt` 即时生效；改 keybox / 补丁 / boot hash 后**必须重启**。
- 真解锁设备的 boot hash 常变全 0，要从可信同版本设备取正确值，别跨固件套用。
- 换 keybox 会改变设备证明状态，**不可逆**，动手前告知。

## §5 怎么验证结果

1. **看结论卡**：春秋首页顶部是 verdict 卡（`Normal` / 命中列表）；有命中时会浮出「发现异常：解决方案（5s）」，**5 秒后自动消失**，截图要快。Maple 要展开条目看「检测依据」，别只看颜色。
2. **看硬证据**：`filter_count.json` 计数、`/data/adb/modules` 变更、属性值（`getprop | grep -iE "spoof|pihooks|pixelprops|resetprop"`）、`ls -lZ` 的属主/权限/context。
3. **截图**：`adb exec-out screencap -p > shot.png` 然后读图。Android 17 部分机型 `uiautomator dump` 直接失败，不要依赖它。用户正在通话/游戏时只截必要的一次，别循环截屏。
4. **等待**：开机后 20 秒–5 分钟再测；挂载、快照、时间同步尚未收敛会造"假命中"。

## §6 卡住时要收集什么（对应两份文档的 issue 要求）

- 命中条目的**完整原文 + 展开的「检测依据」**（不要只发"检测到 Root"）；
- `uname -a`、系统版本、安全补丁日期；
- root 管理器与版本、`ls /data/adb/modules` 全量；
- LSPosed/Xposed 模块列表与作用域；
- 是否用了改机 / PIF / TEE 模拟 / 应用隐藏类模块；
- `getprop | grep -iE "spoof|pihooks|pixelprops|resetprop"` 输出。

## §7 风险清单（做之前先想）

| 操作 | 风险 |
|---|---|
| 回锁 Bootloader / 恢复原厂 | 需全部分区原厂且机型支持，否则变砖；**不可逆** |
| 换 keybox / RKP 密钥 | 改变设备证明与密钥供应状态，不一定可逆 |
| 恢复出厂 | 清数据；`/data/local/tmp` inode 会重来，但其它配置全丢 |
| 改安全补丁同步 | 影响 attestation，改完必须重启 |
| 卸载/替换 root 管理器 | 可能丢失现有模块与配置；先 `tar` 备份 `/data/adb` 相关目录 |
| 删 `/data` 下文件 | 只删详情点名路径，别整目录清 |

**建议备份**：`su -c "tar -czf /sdcard/detector_backup_$(date +%Y%m%d).tgz /data/adb/modules /data/misc/hide_my_applist_* /data/adb/tricky_store 2>/dev/null"`
