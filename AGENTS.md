# AGENTS.md — Kindle 改装一条龙 SOP（给 AI Agent）

按本文件执行。按顺序推进，**任何一步不满足前置条件就停止，不要猜、不要硬上、不要跳过确认**。

## 0. 红线（不可违反）

1. **只服务用户自己拥有的设备**，且必须先核验型号与固件。
2. **不写死单一型号，但必须先按官方表核对**：用 `scripts/check_compat.py` 传入用户的序列号（前 8 位或前 3 位机型码）与 `system/version.txt` 里的固件版本，查 `data/kindle-models.json` 与 `data/jailbreaks.json`。只有结果里出现 `WinterBreak` 或 `AdBreak`（本项目自动化覆盖的两条）才继续自动越狱；官方有其他路线时引导用户去 [KindleModding 官方向导](https://kindlemodding.org/jailbreak-wizard.html) 自行越狱，装好 KOReader 后再回来执行阶段 C；查不到任何路线就立即停止，不写入任何文件。
3. **严禁 LanguageBreak**：清空整台设备的方案本项目不使用，不给 `--method languagebreak`，不引导用户走这条路。
4. **越狱必须拿到用户明确「同意」**后才能执行 `install-jailbreak`，且必须先把下方风险确认原文原样发给用户。
5. **动手前强制要求用户备份 `documents`** 到电脑，并确认已备份。
6. **不代持、不记录、不猜测任何账号密码或 API Key**。微信读书和 Z-library 的登录一律由用户在设备上亲自完成。
7. 只有上游 `scripts/kindle_helper.py` 和本仓库 `scripts/apply_ui.py` 可以写 Kindle 盘，不要自己手工解压拷贝越狱包或插件。
8. 越狱、插件、KOReader 全部运行时从官方 Release 下载并核对 `pins.json` 里的 SHA-256，校验失败即停，不换源跳过。

## 1. 关于「原有电子书会不会被清空」的正确说法

如实告诉用户，不要含糊：

> 默认 WinterBreak 越狱**不会清空 `documents` 里的原有电子书**；只有 LanguageBreak 才会清空整台设备，本项目禁止使用。但越狱有失保和变砖风险，所以动手前请务必先把 `documents` 整个复制到电脑备份。

## 2. 阶段 A｜核验与风险确认

1. 向用户要到**序列号前 8 位**（Kindle → 设置 → 设备选项 → 设备信息；或直接给前 3 位机型码）和**固件版本**，并确认锁屏是否有广告、能否注册亚马逊账号。先跑兼容核对（本仓库的 `check_compat.py`，无需插线）：

```bash
python3 scripts/check_compat.py --serial <序列号> --firmware <固件> [--ads] [--unregistered]
```

   - `auto_supported` 里有 `WinterBreak` 或 `AdBreak` → 进入下一步。
   - 只有 `official_only` → 告诉用户去 [官方向导](https://kindlemodding.org/jailbreak-wizard.html) 按其推荐路线手动越狱并装好 KOReader，之后跳到阶段 C；**不要自己套用上游脚本**。
   - `ok=false` → **停止**，明确告知当前型号固件没有可用越狱，不写任何东西。

2. 插上数据线（`>= 5.18.1` 走 AdBreak，需要先联网下载锁屏广告，**不要开飞行模式**；其余路线开始时开飞行模式），克隆上游 skill（v0.1，MIT）：

```bash
git clone --branch v0.1 https://github.com/LiamZJU/kindle-weread-skill.git /tmp/kindle-weread-skill
cd /tmp/kindle-weread-skill
python3 scripts/kindle_helper.py self-check --json
python3 scripts/kindle_helper.py detect --json
```

3. 核对 `detect` 返回的 `firmware`、`architecture`、`jailbreak_method` 与步骤 1 的结论一致；若上游 `SERIAL_PREFIXES` 认不出较新型号，以 `check_compat.py` 的官方表结果为准，但**固件与越狱路线必须一致**，否则停止。
4. 原样发送以下确认（按路线替换「WinterBreak / AdBreak」），等用户回复「同意」：

```text
越狱会让这台 Kindle 失去亚马逊保修。失败时可能变砖：开不了机，或者卡在更新失败。
默认的 WinterBreak / AdBreak 路线不会清空 documents 里的原有电子书，但动手前请先把 documents 整个复制到电脑备份。
恢复方法：设备还能开机时按 https://kindlemodding.org/jailbreaking/unjailbreaking.html 退出越狱并装回官方固件；
若卡在 Update Failed，按 https://kindlemodding.org/jailbreaking/recovering-from-a-reset.html 把对应机型官方固件 .bin 放到 Kindle 根目录后重启；
电脑完全认不出磁盘时，工具修不好。
请确认已备份 documents，并回复「同意」才继续。
```

## 3. 阶段 B｜越狱 + KUAL + KOReader + 微信读书插件

在 `/tmp/kindle-weread-skill` 下依次跑（ `--json` 看每一步的 `message` 和 `error` ）：

```bash
python3 scripts/kindle_helper.py clean-ota --json
python3 scripts/kindle_helper.py install-jailbreak --i-accept-jailbreak-risk --json
```

- 把返回的 `message` 原样交给用户：WinterBreak 在商店点 WinterBreak 图标触发；AdBreak 先点锁屏广告再按弹窗操作。完成后重启。
- 等用户回复「已重启」并重新插线后，跑 `detect --json`，确认 `JAILBROKEN.txt` 出现、「更新您的 Kindle」发灰，**不装 Hotfix**；若根目录多放了 `Update_hotfix_universal.bin`，跑 `clean-ota --include-hotfix --json`。

```bash
python3 scripts/kindle_helper.py install-kual --json
```

- 若返回需要在屏幕上操作：让用户弹出 Kindle，在搜索栏输入 `;log mrpi`，完成后重新插线。

```bash
# 固件 >= 5.16.3 用 kindlehf；< 5.16.3 用 kindlepw2（以 check_compat.py 输出为准）
python3 scripts/kindle_helper.py install-koreader --arch <kindlehf|kindlepw2> --json
python3 scripts/kindle_helper.py install-plugin --choice weread --no-simpleui --json
python3 scripts/kindle_helper.py finalize --json
```

- 若 `check_compat.py` 给出 `koreader-kindle-legacy` 或 `koreader-kindle`（带键盘老机 / K4、KT、PW1），上游脚本没有这两个包，请按 [KOReader 官方 Wiki](https://github.com/koreader/koreader/wiki/Installation-on-Kindle-devices) 手动安装 KOReader，再跳到阶段 C。
- **`--no-simpleui` 不能省**：我们要装原版 SimpleUI 3.2.0，不要乔木分支的资讯和导航 bug。
- `--no-simpleui` 仍会装上 `weread.koplugin` 与扫码登录引导 `wekindle.koplugin`。**weread.koplugin 不依赖乔木**：它自己注册 `weread_bookshelf` 动作，原生「工具 → 微信读书」也在，换 SimpleUI 不动插件和登录态。
- 网络不稳时给下载命令加 `--mirror https://ghfast.top/`；只重试同一条命令，不改 pins、不跳校验。
- 某步失败就如实报 `error` 并停下，不要假装装完。

## 4. 阶段 C｜换原版 SimpleUI 3.2.0 + Z-library + 底栏图标

要求用户**先在 Kindle 上退出 KOReader**（KOReader 开着时 USB 不识别），再插线，确认 `/Volumes/Kindle` 出现。

```bash
git clone https://github.com/hansoncore-del/kindle-wechatreading-zlibrary.git /tmp/kindle-wechatreading-zlibrary
cd /tmp/kindle-wechatreading-zlibrary
python3 scripts/apply_ui.py --check
python3 scripts/apply_ui.py
```

脚本会一次做完：校验是已越狱且已有 KOReader + weread.koplugin 的 Kindle 盘（不限定单一型号/固件）→ 备份现有 `simpleui.koplugin` 与 `settings/simpleui` → 下载并 SHA-256 校验 SimpleUI 3.2.0 与 zlibrary.koplugin → 替换/安装 → 写底栏与启动项（微信读书绑到 `weread_bookshelf`）→ 复制两个自定义图标 → 核对结果 → 安全弹出磁盘。原有微信读书插件和扫码登录状态完全不动。

完成后告诉用户弹出设备、重启 KOReader。

## 5. 阶段 D｜账号登录（必须用户本人完成）

明确告知以下两点，不要代填任何凭据：

1. **微信读书**：打开底栏「微信读书」→ 按屏幕提示，先在手机微信读书「我 → 设置 → 微信读书 Skill」获取 API Key，再在 Kindle 上点「显示二维码」扫码登录。书架里的书是**先下载成本地 EPUB 再读**，能否下全取决于本人账号的会员/已购权益。
2. **Z-library**：KOReader 顶部主菜单 → 独立一项 `Z-library`（不在「搜索」下面，可能在菜单第二页）→ Settings → Set base URL（自动发现服务器）/ Set credentials（填自己的邮箱密码）→ Search 搜书。仅用于有权阅读的内容。

## 6. 验收清单（全部确认才算完成）

- [ ] 底栏 5 项：书库 / 首页 / 历史 / 微信读书 / Z-library，长按底栏可进设置
- [ ] 微信读书图标是黑气泡+两个白点，Z-library 是粗黑大 Z，两者不同
- [ ] 微信读书扫码登录成功，能打开一本书的正文
- [ ] Z-library 用自己的账号登录并成功搜到书
- [ ] 原有 `documents` 电子书仍在（未清空）
- [ ] 「更新您的 Kindle」为灰色，未安装官方系统更新

## 7. 常见坑（实测）

| 现象 | 处理 |
|---|---|
| 插线 Mac/PC 认不到 Kindle | KOReader 还开着；先退出 KOReader（或长按电源重启），拔线等 2 秒再插 |
| 越狱重启后断 USB | 正常，重新插线再跑 `detect` |
| 首次开机向导强制登录亚马逊账号 | 需用一个临时亚马逊账号登录后才能进主页 |
| GitHub 下载失败 | 先加 `--mirror https://ghfast.top/` 重试；别一上来就怪网络 |
| `;log mrpi` 没反应 | 重启 Kindle 再试一次；仍不行再改用 KUAL launcher `peki` |
| 底栏图标没变 | 确认 `settings/simpleui/sui_icons/` 下两个 PNG 存在，重启 KOReader |

## 8. 恢复与系统更新

见 [docs/SAFETY.md](docs/SAFETY.md)。改装后不要点「更新您的 Kindle」，装上官方系统更新会导致越狱失效。
