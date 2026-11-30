# Android Detector Fix（安卓检测器速查 / 修复 / 从零隐藏）

一个给 AI Agent（豆包工作 / Claude Code / 其他支持 SKILL.md 的 Agent）用的技能：处理安卓环境检测器（春秋 Native check、Maple 检测及同类）报出的条目，也能在一台已 root 但从未隐藏过的设备上从零搭一套 root 隐藏方案。

- **路径 A 修复**：拿条目原文 → 在本地索引命中 → 归入「症候族」→ 按族执行标准动作 → 复测闭环
- **路径 B 从零隐藏**：勘察设备 → **询问用户选档位与分层** → 逐层安装 → 每层对基线 → 收尾对账
- 内置春秋 / Maple 两套条目索引、症候族动作矩阵、adb 操作手册、HMA-OSS 配置安全修改脚本
- 仅依赖 Python 3 标准库 + adb，无需第三方包

## 使用

1. 把整个文件夹放进你的 Agent 技能目录（如 `workspace/.user_skills/`）
2. 手机开启 USB 调试并连上电脑，`adb devices` 能看到设备
3. 对 Agent 说：
   - 「春秋报了隐藏应用列表生效2，帮我处理」
   - 「这台刚 root 还没隐藏过，帮我配一套隐藏方案」

直接命令行也能用（安全改 HMA-OSS 单个应用的布尔开关）：

```bash
python3 scripts/hma_scope_set.py --pkg com.chunqiunativecheck --list
python3 scripts/hma_scope_set.py --pkg com.chunqiunativecheck --field hideInstallationSource --value false
```

## 文件

```
SKILL.md                          技能说明：两条路径、索引查法、硬性执行原则、误报清单
references/fix-matrix.md          症候族 → 动作顺序 → 互相牵制 → 能力清单（路径 A 先看）
references/hide-from-zero.md      隐藏分层与候选模块 → 档位预设 → 询问模板 → 安装顺序（路径 B 先看）
references/chunqiu.md             春秋条目索引（基线 4.6.3）
references/maple.md               Maple 条目族索引（基线 2.6.0）
references/device-playbook.md     adb 勘察命令、HMA-OSS 配置结构、密钥模块配置、验证手段、风险清单
scripts/hma_scope_set.py          安全改 HMA-OSS 配置（自动备份、复原属主/权限/context、重启 App、回读校验）
```

## 当前热门隐藏组合（2026-11）

元模块 NoMount（部分管理器自带）+ Zygisk-Next + HMA-OSS + OhMyKeymint + fgetpriority。
Zygisk-Next 已内置挂载卸载 / 隐藏，不再需要 Shamiko。技能会在安装前把档位与每层模块列出来让你选，不会自行决定。

## 注意

- 只用于自己设备上的环境调试，不要用于绕过他人应用的风控、反作弊或作弊
- 回锁 Bootloader、换 keybox、恢复出厂等不可逆操作，技能会先停下说明并等确认
- 检测器条目随版本变化，命中不到先确认版本号
