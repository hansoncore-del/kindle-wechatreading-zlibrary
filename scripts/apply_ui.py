#!/usr/bin/env python3
"""第二阶段：已越狱并装好 KOReader 的 Kindle 上，安装原版 SimpleUI 3.2.0 + Z-library + 自定义底栏。

只使用 Python 3 标准库。SimpleUI / Z-library / weread.koplugin 都是纯 Lua 插件，
不区分 KP3 或其他型号；本脚本只做安全边界校验（必须是已越狱且已有 KOReader 的 Kindle 盘），
不再写死某一个型号或固件。越狱阶段的型号/固件匹配请用 scripts/check_compat.py 查官方表。
"""

import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PINS = json.loads((ROOT / "pins.json").read_text(encoding="utf-8"))


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def die(msg):
    log(f"[STOP] {msg}")
    sys.exit(2)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def version_cmp(v1, v2):
    a = [int(x) for x in v1.split(".")]
    b = [int(x) for x in v2.split(".")]
    for i in range(max(len(a), len(b))):
        n1 = a[i] if i < len(a) else 0
        n2 = b[i] if i < len(b) else 0
        if n1 != n2:
            return 1 if n1 > n2 else -1
    return 0


def find_kindle(explicit=None):
    """找到真正的 Kindle 盘，校验其已越狱且装好了 KOReader 和 weread.koplugin。"""
    candidates = []
    if explicit:
        candidates = [Path(explicit)]
    elif sys.platform == "darwin":
        vol = Path("/Volumes")
        if vol.is_dir():
            candidates = [p for p in vol.iterdir()
                          if p.is_dir() and p.name not in ("Macintosh HD", "Recovery")]
    elif sys.platform.startswith("linux"):
        for base in ("/media", "/mnt", "/run/media"):
            b = Path(base)
            if b.is_dir():
                for user in b.iterdir():
                    candidates.extend(user.iterdir() if user.is_dir() else [user])
    else:
        candidates = [Path(f"{chr(c)}:\\") for c in range(ord("C"), ord("Z") + 1)]

    found = None
    for p in candidates:
        try:
            if (p / "system").is_dir() and (p / "documents").is_dir():
                if (p / "system" / "version.txt").exists() or (p / "dictionaries").exists():
                    found = p
                    break
        except OSError:
            continue
    if not found:
        die("没找到已挂载的 Kindle。请先退出 KOReader（它开着时 USB 不识别），再插一次数据线。")

    ver_file = found / "system" / "version.txt"
    raw_ver = ver_file.read_text(encoding="utf-8", errors="ignore").strip() if ver_file.exists() else ""
    firmware = raw_ver.split()[-1] if raw_ver else ""
    log(f"[INFO] 设备路径: {found} | 固件: {firmware or '未知'}")

    if firmware:
        expected_ko = "koreader-kindlehf" if version_cmp(firmware, "5.16.3") >= 0 else "koreader-kindlepw2"
        log(f"[INFO] 按官方规则，此固件通常对应 KOReader 包：{expected_ko}")
    else:
        die("读不到 system/version.txt，无法确认固件；请提供真实 Kindle 盘，不做盲写。")

    if not (found / "documents" / "JAILBROKEN.txt").exists():
        die("没有找到 documents/JAILBROKEN.txt，越狱尚未完成；请先按 AGENTS.md 阶段 B 完成越狱。")

    ko = found / "koreader"
    if not (ko / "plugins").is_dir():
        die("没有找到 KOReader 安装，请先按 AGENTS.md 阶段 B 安装 KOReader。")
    if not (ko / "plugins" / "weread.koplugin" / "main.lua").exists():
        die("没有找到 weread.koplugin，请先按 AGENTS.md 阶段 B 安装微信读书插件。")

    return found, firmware


def download_verified(entry, mirror=None, workdir=None):
    url = entry["url"]
    if mirror:
        url = mirror.rstrip("/") + "/" + url
    dest = Path(workdir) / os.path.basename(entry["url"])
    expected = entry["sha256"]

    for attempt in (1, 2):
        try:
            log(f"[INFO] 下载 {entry['version']} ({'镜像' if mirror else '官方'}) ...")
            req = urllib.request.Request(url, headers={"User-Agent": "kindle-wechatreading-zlibrary"})
            with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
                shutil.copyfileobj(r, f)
            got = sha256_file(dest)
            if got != expected:
                raise ValueError(f"SHA-256 不匹配: 期望 {expected}，实际 {got}")
            log(f"[OK] 校验通过 {dest.name}")
            return dest
        except Exception as e:
            log(f"[WARN] 第 {attempt} 次失败: {e}")
            if dest.exists():
                dest.unlink()
    die(f"下载或校验失败：{entry['url']}。可尝试 --mirror https://ghfast.top/，不要跳过校验。")


def safe_extract(zip_path, target_dir):
    """安全解压：拒绝绝对路径、.. 和符号链接。"""
    target_dir = Path(target_dir)
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            name = info.filename
            if name.startswith("/") or ".." in Path(name).parts:
                die(f"压缩包含不安全路径: {name}")
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                die(f"压缩包含符号链接: {name}")
        z.extractall(target_dir)


def backup_existing(kindle, backup_root):
    ko = kindle / "koreader"
    stamp = time.strftime("%Y%m%d-%H%M%S")
    dest = Path(backup_root) / stamp
    for rel in ("plugins/simpleui.koplugin", "settings/simpleui", "settings/news_settings.lua"):
        src = ko / rel
        if not src.exists():
            continue
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, out, dirs_exist_ok=True)
        else:
            shutil.copy2(src, out)
    log(f"[OK] 已备份到 {dest}")
    return dest


def install_from_zip(zip_path, extract_subdir, dest_dir):
    with tempfile.TemporaryDirectory() as tmp:
        safe_extract(zip_path, tmp)
        src = Path(tmp) / extract_subdir
        if not (src / "main.lua").exists() and not (src / "_meta.lua").exists():
            die(f"解压后目录不对：{extract_subdir} 里没有插件入口")
        dest = Path(dest_dir)
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(src, dest)
        count = sum(1 for p in dest.rglob("*") if p.is_file() and not p.name.startswith("._"))
        log(f"[OK] 安装 {dest.name}（{count} 个文件）")


TABS_BLOCK = '''    ["simpleui_bar_tabs"] = {
        [1] = "home",
        [2] = "homescreen",
        [3] = "history",
        [4] = "custom_qa_2",
        [5] = "custom_qa_3",
    },'''

QA_BLOCK = '''    ["simpleui_qa_custom_qa_2"] = {
        ["dispatcher_action"] = "weread_bookshelf",
        ["icon"] = "/mnt/us/koreader/settings/simpleui/sui_icons/weread.png",
        ["label"] = "微信读书",
    },
    ["simpleui_qa_custom_qa_3"] = {
        ["dispatcher_action"] = "zlibrary_search",
        ["icon"] = "/mnt/us/koreader/settings/simpleui/sui_icons/zlibrary.png",
        ["label"] = "Z-library",
    },
    ["simpleui_qa_list"] = {
        [1] = "custom_qa_2",
        [2] = "custom_qa_3",
    },'''


def patch_sui_settings(ko):
    path = ko / "settings" / "simpleui" / "sui_settings.lua"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        s = 'return {\n' + TABS_BLOCK + '\n    ["simpleui_loaded_version"] = "3.2.0",\n' + QA_BLOCK + '\n}\n'
        path.write_text(s, encoding="utf-8")
        log("[OK] 新建 sui_settings.lua")
        return

    raw = path.read_text(encoding="utf-8")
    # 替换底栏列表（含任意旧数量）
    new_s, n = re.subn(
        r'    \["simpleui_bar_tabs"\] = \{.*?\n    \},',
        TABS_BLOCK, raw, count=1, flags=re.S)
    if n == 0:
        die("sui_settings.lua 里找不到 simpleui_bar_tabs，已停止，未改动原设置。")
    raw = new_s

    # 清掉旧的 custom_qa_* 定义（含「我的资讯」入口），再写入新的两条
    raw = re.sub(r'    \["simpleui_qa_custom_qa_\d+"\] = \{.*?\n    \},\n', '', raw, flags=re.S)
    raw = re.sub(r'    \["simpleui_qa_list"\] = \{.*?\n    \},\n', '', raw, flags=re.S)
    raw = re.sub(r'    \["simpleui_loaded_version"\] = "[^"]*",\n',
                 '    ["simpleui_loaded_version"] = "3.2.0",\n', raw, count=1)
    if '["simpleui_loaded_version"]' not in raw:
        raw = raw.rstrip() + '\n    ["simpleui_loaded_version"] = "3.2.0",\n'

    idx = raw.rfind("}")
    if idx < 0:
        die("sui_settings.lua 结构异常，已停止。")
    raw = raw[:idx] + QA_BLOCK + "\n" + raw[idx:]
    path.write_text(raw, encoding="utf-8")
    log("[OK] 更新 sui_settings.lua（底栏 5 项 + 微信读书/Z-library 图标）")


def patch_start_with(kindle, ko):
    # KOReader 在 Kindle 上的主配置通常位于根目录 settings.reader.lua
    path = kindle / "settings.reader.lua"
    if not path.exists():
        path = ko / "settings" / "readers.lua"
    if not path.exists():
        return
    raw = path.read_text(encoding="utf-8", errors="ignore")
    val = '"homescreen_simpleui"'
    if re.search(r'\["start_with"\]\s*=', raw):
        raw = re.sub(r'(\["start_with"\]\s*=\s*)"[^"]*"', r'\g<1>' + val, raw, count=1)
    else:
        idx = raw.rfind("}")
        if idx < 0:
            return
        raw = raw[:idx] + f'    ["start_with"] = {val},\n' + raw[idx:]
    path.write_text(raw, encoding="utf-8")
    log(f"[OK] 启动主页设为 homescreen_simpleui ({path.name})")


def main():
    ap = argparse.ArgumentParser(description="第二阶段：SimpleUI 3.2.0 + Z-library + 底栏图标（适用于各型号已越狱 Kindle）")
    ap.add_argument("--path", help="指定 Kindle 挂载路径")
    ap.add_argument("--check", action="store_true", help="只核验型号/固件/现状，不写入")
    ap.add_argument("--dry-run", action="store_true", help="只打印将执行的操作，不写入")
    ap.add_argument("--mirror", help="GitHub 镜像前缀，如 https://ghfast.top/")
    ap.add_argument("--backup-root", default=str(ROOT / "backups"), help="备份目录")
    args = ap.parse_args()

    kindle, firmware = find_kindle(args.path)
    ko = kindle / "koreader"
    log(f"[OK] 安全边界通过：已越狱 + 已有 KOReader 与 weread.koplugin（固件 {firmware}）")
    log("[INFO] weread.koplugin 独立注册 weread_bookshelf，不依赖乔木，本次不改动它及其登录态。")
    if args.check:
        log("[OK] --check 完成，未写入任何内容。")
        return

    if args.dry_run:
        log("[DRY-RUN] 将备份现有 SimpleUI 与设置，安装 SimpleUI 3.2.0 与 zlibrary v1.0.72，"
            "更新底栏与图标，然后安全弹出。")
        return

    backup_existing(kindle, args.backup_root)

    with tempfile.TemporaryDirectory() as tmp:
        ui_zip = download_verified(PINS["simpleui"], args.mirror, tmp)
        zl_zip = download_verified(PINS["zlibrary"], args.mirror, tmp)
        install_from_zip(ui_zip, PINS["simpleui"]["extract_dir"], ko / "plugins" / "simpleui.koplugin")
        install_from_zip(zl_zip, PINS["zlibrary"]["extract_dir"], ko / "plugins" / "zlibrary.koplugin")

    icons_dest = ko / "settings" / "simpleui" / "sui_icons"
    icons_dest.mkdir(parents=True, exist_ok=True)
    encoded = json.loads((ROOT / "assets" / "icons.json").read_text(encoding="utf-8"))
    for name in ("weread.png", "zlibrary.png"):
        png = ROOT / "assets" / name
        if png.exists():
            data = png.read_bytes()
        else:
            item = encoded[name]
            data = base64.b64decode(item["base64"])
            if hashlib.sha256(data).hexdigest() != item["sha256"]:
                die(f"图标 {name} 校验失败")
        (icons_dest / name).write_bytes(data)
    log("[OK] 图标就位")

    patch_sui_settings(ko)
    patch_start_with(kindle, ko)

    # 校验
    checks = [
        (ko / "plugins" / "simpleui.koplugin" / "_meta.lua").exists(),
        (ko / "plugins" / "zlibrary.koplugin" / "main.lua").exists(),
        (icons_dest / "weread.png").exists(),
        (icons_dest / "zlibrary.png").exists(),
        '"custom_qa_2"' in (ko / "settings" / "simpleui" / "sui_settings.lua").read_text(encoding="utf-8"),
    ]
    if not all(checks):
        die("安装后校验未通过，请检查备份并重试。")
    log("[OK] 全部校验通过")

    if sys.platform == "darwin":
        r = subprocess.run(["diskutil", "eject", str(kindle)], capture_output=True, text=True)
        if r.returncode == 0:
            log("[OK] 已安全弹出 Kindle")
        else:
            log(f"[提示] 自动弹出未成功（{r.stderr.strip()}），请从 Finder 手动推出后再拔线。")
    else:
        log("[提示] 请从系统安全弹出 Kindle 后再拔线。")


if __name__ == "__main__":
    main()
