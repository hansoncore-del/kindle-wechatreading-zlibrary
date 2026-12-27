# 实测踩坑记录

| 现象 | 原因 | 处理 |
|---|---|---|
| 插着线但 Mac/PC 认不到 Kindle | KOReader 运行时占住 USB，不会切到 U 盘模式 | 先在 Kindle 上退出 KOReader（长按电源重启最省事），拔线等 2 秒再插 |
| 越狱重启后 USB 断开 | 重启过程正常现象 | 重新插线，再跑 `detect` |
| 首次开机向导强制注册/登录亚马逊账号 | 原生系统限制，没有 Skip | 注册一个临时亚马逊账号登录后进主页 |
| GitHub 下载失败 | 网络波动或直连被断 | 先在原命令加 `--mirror https://ghfast.top/` 重试；别急着判定网络坏了（实测也有镜像挂、直连正常的情况） |
| 搜索栏输 `;log mrpi` 无反应 | MRPI 未触发 | 重启 Kindle 再试；仍不行用 `install-kual --launcher peki` 后在书库点开 KUAL |
| KP3 上部分 HTTPS RSS 源同步失败 | 老固件 curl/TLS 兼容问题 | 换 HTTP 源或改在电脑端生成 EPUB 后 USB 拷贝（本项目默认不带资讯订阅） |
| 微信读书书架点书显示「下载全书」而非在线看 | `weread.koplugin` 的设计：先下成本地 EPUB 再读 | 正常；能否下全取决于本人账号的会员/已购权益 |
| 找不到 Z-library 入口 | 它在 KOReader 顶部主菜单里是独立一项，与「搜索」平级，可能在菜单第二页 | 顶部菜单 → `Z-library` → Settings → Set base URL / Set credentials |
| 底栏图标还是默认的 | 图标没拷进 `settings/simpleui/sui_icons/`，或设置未更新 | 重跑 `python3 scripts/apply_ui.py`，然后完全退出再开 KOReader |
| 想退回乔木版 | 第二阶段脚本已把旧插件和设置备份到 `backups/` | 把备份目录里的 `simpleui.koplugin` 与 `settings/simpleui` 拷回设备对应位置 |
