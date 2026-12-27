# 风险、备份与恢复

## 动手前必读

- **只对自己拥有的 Kindle 操作**，动手前必须用 `scripts/check_compat.py` 按 KindleModding 官方表核对型号与固件；查不到可用路线就停，别硬上。
- 越狱会**失去亚马逊保修**；失败时可能卡在 Update Failed 或无法开机。
- 默认 WinterBreak / AdBreak 路线**不会清空 `documents` 里的原有电子书**；**LanguageBreak 会清空整台设备**，本项目已禁用。
- 但仍请**先把 `documents` 整个复制到电脑**，这是硬性要求，防变砖或误操作。
- 除 AdBreak 外，开始时打开飞行模式避免静默下载固件；AdBreak 需先联网下载锁屏广告，不要开飞行模式。
- 越狱重启后 USB 会断开，需重新插线。

## 改装后

- 不要点「更新您的 Kindle」，也不要把官方固件 `.bin` 放进根目录；装上系统更新会让越狱失效、KOReader 可能打不开。
- WinterBreak 成功后「更新您的 Kindle」变灰是**正常现象**，说明更新已被拦住，不需要额外装 Hotfix。

## 恢复路线

1. **只想卸掉 KOReader**：删掉 Kindle 上的 `koreader` 目录和 `extensions/koreader`，KUAL 可留；书仍在 `documents`。
2. **回到官方系统**：按 [KindleModding 退出越狱说明](https://kindlemodding.org/jailbreaking/unjailbreaking.html)，先恢复 OTA、再恢复出厂、装回官方固件 `.bin`。
3. **卡在 Update Failed**：按 [恢复说明](https://kindlemodding.org/jailbreaking/recovering-from-a-reset.html)，把对应机型官方固件 `.bin` 放到 USB 根目录后重启。
4. **开不了机**：长按电源约 40 秒强制重启；还能被电脑识别就用官方固件 `.bin` 恢复，电脑完全认不出盘时本工具修不了。
5. **越狱文件已写入但还没在屏幕上点 WinterBreak**：先别点商店图标，按 [WinterBreak 说明](https://kindlemodding.org/jailbreaking/WinterBreak/) 处理 LocalStorage / Factory Reset。

## 账号与内容边界

微信读书与 Z-library 都由使用者本人登录，本项目不保存、不代填任何凭据。请遵守各自服务条款和当地法律，只通过 Z-library 检索、获取你有权阅读的公开领域或已授权作品。
