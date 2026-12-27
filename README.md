# kindle-wechatreading-zlibrary

把一台 Kindle 改装成「干净书架 + 微信读书 + Z-library 搜书」的整套配方，给人和 AI Agent 都能照着一条龙复现。

> 基于真实改装记录整理，不是理论教程。所有第三方安装包都在**运行时从官方 Release 现下并校验 SHA-256**，本仓库不打包越狱程序、KOReader、微信读书插件或 Z-library 插件的源码/二进制。

## 先说清楚：支持谁、有什么风险

### 支持范围：插件几乎全型号，越狱按官方表查

要分两层看，别混为一谈：

| 层 | 兼容性 |
|---|---|
| **KOReader + 微信读书 + Z-library + 原版 SimpleUI** | 基本全型号通用。KOReader 官方明确「所有已越狱的 Kindle 都能装」，只是按机型/固件分 4 个安装包；这几个插件都是纯 Lua，不挑型号。 |
| **越狱这一步** | **不是所有型号固件都能越狱**。KindleModding 官方有 31 个型号、14 条越狱路线的匹配表，按「型号 + 固件 + 是否带广告 + 能否注册亚马逊账号」决定；有些组合目前压根没有越狱方案。 |

本项目内置了 KindleModding 官方的 `models.json` / `jailbreaks.json` 快照，`check_compat.py` 会照着官方向导同一套规则给出结论：

```bash
python3 scripts/check_compat.py --serial G090G10573650T3N --firmware 5.16.2.1.1 --registered
```

- **自动支持**：官方匹配结果里有 `WinterBreak` 或 `AdBreak` 的设备（上游 `kindle-weread-skill` 已实现这两条），Agent 可以一条龙装完。
- **手动越狱后再回来**：官方有 SpiderCat / Véra / WinterBreak2 / SpringBreak / Nosebleed / Sanctuary / Shadow 等路线，但上游脚本没覆盖，本项目不擅自操作；请按 [官方向导](https://kindlemodding.org/jailbreak-wizard.html) 越狱并装好 KOReader，再回来跑阶段 C 的界面脚本。
- **无方案就停**：表里查不到匹配，直接停下，绝不猜、不硬上。

真机实测基准仍是 **KP3（G090）+ 5.16.2.1.1 + WinterBreak v2.1.0 + KOReader v2026.07.1 `kindlepw2`**；其他组合属「按官方表放行」，不是逐台实测，所以越狱前必须做下面说的备份和确认。

### 越狱风险与「原有电子书会不会被清空」

- 越狱会**失去亚马逊保修**，失败时可能卡在 Update Failed 或开不了机。
- 默认 WinterBreak / AdBreak 路线**不会清空 `documents` 里的原有电子书**。
- 但**LanguageBreak 会清空整台设备**——本项目明确禁用，不提供这个选项。
- 即便如此，**动手前仍必须把 `documents` 整个复制到电脑备份**，这是硬性前置条件；恢复方法见 [docs/SAFETY.md](docs/SAFETY.md)。

### 两个账号要本人登录

微信读书和 Z-library **都需要使用者自己的账号**，本项目不预置、不代存、不收集任何账号密码或 API Key：

- **微信读书**：手机端「我 → 设置 → 微信读书 Skill」获取 API Key，Kindle 上扫二维码登录；能下载哪些书取决于你自己的会员/已购权益。
- **Z-library**：顶部主菜单 → `Z-library` → Settings → Set base URL / Set credentials，填自己的账号。请只用于检索和获取你有权阅读的公开领域或已授权作品，遵守当地法律和服务条款。

## 装完是什么样

KOReader + 原版 SimpleUI 3.2.0，底栏 5 个入口：

**书库 · 首页 · 历史 · 微信读书 · Z-library**

- 微信读书图标：官方对话气泡的黑白反色版（黑气泡 + 两个白点）
- Z-library 图标：一个粗黑的大 Z
- 没有资讯流、没有 AI 加料，也没有乔木版的返回导航 bug（长按底栏可进设置）

### 微信读书插件不用乔木，也不用重装

`weread.koplugin` 是独立装在 `koreader/plugins/weread.koplugin/` 的，它自己就在 KOReader 里注册了 `weread_bookshelf` 等快捷动作，原生「工具 → 微信读书」菜单也在。乔木 SimpleUI 只是当年顺手装上的主页皮肤，**不是微信读书插件的运行依赖**。

所以从乔木换到原版 SimpleUI 时：插件不动、扫码登录状态不动、书架和进度不动，只需把底栏的「微信读书」入口绑到它自带的 `weread_bookshelf` 动作即可（本项目脚本已经配好）。

## 给 Agent 的一句话指令

把这段发给你的 Agent（Claude Code / Codex / Cursor 等），它会按 [AGENTS.md](AGENTS.md) 走完：

```text
按 https://github.com/hansoncore-del/kindle-wechatreading-zlibrary 的 AGENTS.md
帮我把 Kindle 改装成 KOReader + 微信读书 + Z-library。
先核验型号和固件，不支持就停下别动手；越狱前先让我备份 documents 并明确同意。
```

## 手动执行（已越狱、已装 KOReader 的设备）

前置：退出 KOReader（否则 USB 不识别）→ 插数据线 → 确认 `/Volumes/Kindle` 出现。

```bash
python3 scripts/apply_ui.py --check          # 只核验已越狱/KOReader/插件现状，不写入
python3 scripts/apply_ui.py                  # 备份 + 安装 SimpleUI 3.2.0 + Z-library + 底栏配置 + 图标 + 弹出
```

国内网络不稳可加 `--mirror https://ghfast.top/`；想先看会做什么加 `--dry-run`。
脚本会先把原来的 `simpleui.koplugin` 和 `settings/simpleui` 备份到 `backups/`，随时能退回。

## 目录

| 路径 | 作用 |
|---|---|
| `AGENTS.md` | 给 Agent 的一条龙 SOP（含机型核对、风险确认、账号登录、验收清单） |
| `scripts/check_compat.py` | 按官方表查「型号+固件」能走哪条越狱路线、该用哪个 KOReader 包 |
| `data/` | KindleModding 官方 `models.json` / `jailbreaks.json` 快照（31 型号 / 14 条路线） |
| `scripts/apply_ui.py` | 第二阶段自动安装与校验脚本（跨通用型号） |
| `scripts/make_icons.py` | 重新生成两个底栏图标 |
| `pins.json` | 锁定版本、下载地址与 SHA-256 |
| `assets/icons.json` | 两个底栏 PNG 图标的 base64 与 SHA-256，脚本运行时解码写入设备 |
| `config/sui_settings.snippet.lua` | 底栏与快捷动作配置片段 |
| `docs/SAFETY.md` | 风险、备份、恢复、系统更新注意事项 |
| `docs/TROUBLESHOOTING.md` | 实测踩坑记录 |

## 致谢与许可

本仓库自己写的脚本与文档采用 MIT，见 [LICENSE](LICENSE)。第三方组件各自遵守上游许可：KOReader（AGPL-3.0）、SimpleUI（GPL-3.0）、zlibrary.koplugin（AGPL-3.0）、weread.koplugin、WinterBreak、KUAL、kindle-weread-skill（MIT）。`assets/icons.json` 中的 `weread.png` 为微信读书 App Store 官方图标中通用对话气泡的黑白反色衍生，图形版权与商标归原权利人所有，仅作个人设备上的入口标识。
