#!/usr/bin/env python3
"""按 KindleModding 官方兼容表核对「型号 + 固件 + 广告 + 能否注册」能走哪条越狱路线。

数据来源：https://kindlemodding.org/models.json 与 https://kindlemodding.org/jailbreaks.json
（官方 Find My Jailbreak 向导用的同一份表，快照放在 data/）。只使用 Python 3 标准库。

用法示例：
  python3 scripts/check_compat.py --serial G090G10573650T3N --firmware 5.16.2.1.1 --registered
  python3 scripts/check_compat.py --serial 2BH... --firmware 5.18.1 --registered --ads --json
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = json.loads((ROOT / "data" / "kindle-models.json").read_text(encoding="utf-8"))
JAILBREAKS = json.loads((ROOT / "data" / "jailbreaks.json").read_text(encoding="utf-8"))

# 上游 kindle-weread-skill v0.1 只自动化了这两条路线；其余路线不擅自操作
AUTO_JAILBREAKS = {"WinterBreak", "AdBreak"}
LEGACY_MODELS = {"K2", "DX", "K3"}
OLD_TOUCH_MODELS = {"K4", "KT", "PW"}


def version_cmp(v1, v2):
    a = [int(x) for x in v1.split(".")]
    b = [int(x) for x in v2.split(".")]
    for i in range(max(len(a), len(b))):
        n1 = a[i] if i < len(a) else 0
        n2 = b[i] if i < len(b) else 0
        if n1 != n2:
            return 1 if n1 > n2 else -1
    return 0


def serial_info(serial):
    """与官方 jailbreakFinder.js 的 getSerialInfo 一致。"""
    s = serial.strip().upper().replace(" ", "")
    if len(s) in (2, 3):
        return {"serial_version": 0 if len(s) == 2 else 1, "device_code": s}
    if s.startswith("G"):
        if len(s) < 6:
            return None
        return {"serial_version": 1, "device_code": s[3:6]}
    if s and s[0] in "0123456789ABCDEF":
        if len(s) < 4:
            return None
        return {"serial_version": 0, "device_code": s[2:4]}
    return None


def find_model(serial):
    s = serial.strip().upper().replace(" ", "")
    info = serial_info(s)
    candidates = []
    if info:
        candidates.append(info)
    # 新型号序列号的前 3 位本身就是机型码，官方向导也允许直接输入 2~3 位机型码
    if len(s) >= 3:
        candidates.append({"serial_version": 1, "device_code": s[:3]})
        candidates.append({"serial_version": 0, "device_code": s[:3]})
    if len(s) >= 6:
        candidates.append({"serial_version": 1, "device_code": s[3:6]})
    for c in candidates:
        for m in MODELS:
            if m["serial_version"] < c["serial_version"]:
                continue
            if c["device_code"] in m["device_codes"]:
                return m
    return None


def matching_jailbreaks(model_code, firmware, registered=True, ads=False):
    out = []
    for jb in JAILBREAKS:
        if model_code not in jb["models"]:
            continue
        if jb.get("registration") and not registered:
            continue
        if jb.get("ads") and not ads:
            continue
        ok = False
        for rule in jb["firmwares"]:
            if "all" not in rule["models"] and model_code not in rule["models"]:
                continue
            if firmware in rule["outliers"]["denied"]:
                continue
            if firmware in rule["outliers"]["accepted"] or (
                version_cmp(firmware, rule["min"]) >= 0 and version_cmp(firmware, rule["max"]) <= 0
            ):
                ok = True
                break
        if ok:
            out.append(jb)
    return out


def koreader_package(model_code, firmware):
    """KOReader 官方 Wiki：四个 Kindle 包怎么选。"""
    if model_code in LEGACY_MODELS:
        return "koreader-kindle-legacy"
    if model_code in OLD_TOUCH_MODELS:
        return "koreader-kindle"
    if version_cmp(firmware, "5.16.3") >= 0:
        return "koreader-kindlehf"
    return "koreader-kindlepw2"


def evaluate(serial, firmware, registered=True, ads=False):
    model = find_model(serial)
    if not model:
        return {"ok": False, "reason": "官方机型表里找不到这台设备，无法判断越狱路线，请不要硬上。"}
    code = model["generation_nickname"]
    jbs = matching_jailbreaks(code, firmware, registered, ads)
    auto = [j["name"] for j in jbs if j["name"] in AUTO_JAILBREAKS]
    manual = [j["name"] for j in jbs if j["name"] not in AUTO_JAILBREAKS]
    return {
        "ok": bool(jbs),
        "model_code": code,
        "amazon_name": model["amazon_name"],
        "firmware": firmware,
        "koreader_package": koreader_package(code, firmware),
        "auto_supported": auto,
        "official_only": manual,
        "wizard": "https://kindlemodding.org/jailbreak-wizard.html",
        "reason": (
            "没有可用的越狱方案，请等官方更新，不要硬上。"
            if not jbs else
            ("本项目可自动完成越狱。" if auto else
             "官方有可用越狱，但不在本项目的自动脚本覆盖范围内，请按官方向导手动越狱后再回来跑阶段 C。")
        ),
    }


def main():
    ap = argparse.ArgumentParser(description="按官方表核对 Kindle 越狱与 KOReader 兼容性")
    ap.add_argument("--serial", help="Kindle 序列号（前 8 位即可）")
    ap.add_argument("--firmware", help="固件版本，如 5.16.2.1.1")
    ap.add_argument("--path", help="或直接给 Kindle 挂载目录，自动读 version.txt 和序列号")
    ap.add_argument("--registered", action="store_true", help="可注册亚马逊账号（默认即如此）")
    ap.add_argument("--unregistered", action="store_true", help="设备无法注册亚马逊账号")
    ap.add_argument("--ads", action="store_true", help="锁屏有广告（AdBreak 需要）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    serial = args.serial or ""
    firmware = args.firmware
    if args.path:
        root = Path(args.path)
        vf = root / "system" / "version.txt"
        if vf.exists() and not args.firmware:
            firmware = vf.read_text(encoding="utf-8", errors="ignore").strip().split()[-1]
        if not serial:
            import re
            pat = re.compile(r"\b([A-Z0-9]{16})\b")
            for child in list((root / "system").rglob("*"))[:80]:
                if child.is_file() and child.stat().st_size <= 262144:
                    try:
                        text = child.read_text(encoding="utf-8", errors="replace")
                    except OSError:
                        continue
                    for cand in pat.findall(text):
                        if find_model(cand):
                            serial = cand
                            break
                if serial:
                    break

    if not firmware:
        ap.error("请提供 --firmware，或提供 --path 并从设备读取 version.txt")
    res = evaluate(serial, firmware, not args.unregistered, args.ads)
    res["serial"] = serial
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        if not res["ok"]:
            print(f"[STOP] {res['reason']}")
        else:
            print(f"机型：{res['model_code']} — {res['amazon_name']}")
            print(f"固件：{firmware} ｜ KOReader 包：{res['koreader_package']}")
            print(f"本项目可自动越狱：{', '.join(res['auto_supported']) or '无'}")
            print(f"官方其他路线：{', '.join(res['official_only']) or '无'}")
            print(f"结论：{res['reason']}")
            if not res["auto_supported"]:
                print(f"官方向导：{res['wizard']}")
    sys.exit(0 if res.get("auto_supported") else 2)


if __name__ == "__main__":
    main()
