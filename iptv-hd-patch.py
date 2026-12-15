#!/usr/bin/env python3
# iptv-list 高清补丁：winner 后追加第二条线路（新旧保留），config 加高清源排第一。
# 幂等：重复运行不重复打。自动备份 .bak-hd，语法检查失败自动回滚。
import json, py_compile, shutil, sys, os

BASE = sys.argv[1] if len(sys.argv) > 1 else "/mnt/sda4/iptv-list"
PY = os.path.join(BASE, "iptv_list.py")
CFG = os.path.join(BASE, "config.json")
HD_URL = "https://cdn.jsdelivr.net/gh/shaoyesan7/live-m3u@main/liaoning-telecom-hd.m3u"
MARK = "# HD-BACKUP-PATCH"

BACKUP_BLOCK = '''        deduped.append(winner)
        # HD-BACKUP-PATCH: keep runner-up line (old SD) right after winner (HD first)
        _uk = next((k for k in ("url", "address", "link", "stream") if winner.get(k)), "url")
        _cands = sorted(
            [x for x in es if x.get(_uk) and x.get(_uk) != winner.get(_uk)],
            key=lambda x: (0 if x.get("_telecom") else 1,
                           0 if x.get("matched") else 1,
                           x.get("_pos", 0)))
        if _cands:
            _bak = dict(winner)
            _bak[_uk] = _cands[0].get(_uk)
            for _k in ("catchup", "catchup_source", "catchup-source"):
                if _cands[0].get(_k):
                    _bak[_k] = _cands[0][_k]
            _bak["_backup"] = True
            _bak["_pos"] = winner.get("_pos", 0) + 0.5
            deduped.append(_bak)
'''

def patch_py():
    src = open(PY, encoding="utf-8").read()
    if MARK in src:
        print("py: already patched, skip")
        return
    anchor1 = "        deduped.append(winner)\n"
    anchor2 = '        kid = norm_name(e["tvg_id"])'
    if anchor1 not in src or anchor2 not in src:
        print("py: anchor not found, abort (no change)")
        sys.exit(1)
    if not os.path.exists(PY + ".bak-hd"):
        shutil.copy2(PY, PY + ".bak-hd")
    out = src.replace(anchor1, BACKUP_BLOCK, 1)
    bypass = ('        if e.get("_backup"):  # HD-BACKUP-PATCH bypass tvg-id unique\n'
              '            unique.append(e)\n'
              '            continue\n')
    out = out.replace(anchor2, bypass + anchor2, 1)
    open(PY, "w", encoding="utf-8").write(out)
    try:
        py_compile.compile(PY, doraise=True)
    except Exception as ex:
        shutil.copy2(PY + ".bak-hd", PY)
        print("py: syntax check failed, rolled back:", ex)
        sys.exit(1)
    print("py: patched ok")

def patch_cfg():
    cfg = json.load(open(CFG, encoding="utf-8"))
    sources = None
    if isinstance(cfg, dict):
        for k in ("sources", "source", "playlists", "urls"):
            if isinstance(cfg.get(k), list):
                sources = cfg[k]
                break
    elif isinstance(cfg, list):
        sources = cfg
    if sources is None:
        print("cfg: sources list not found, keys:", list(cfg)[:20] if isinstance(cfg, dict) else type(cfg))
        sys.exit(1)
    def url_of(s):
        return s.get("url", "") if isinstance(s, dict) else str(s)
    if any("liaoning-telecom-hd" in url_of(s) for s in sources):
        print("cfg: hd source already present, skip")
        return
    if not os.path.exists(CFG + ".bak-hd"):
        shutil.copy2(CFG, CFG + ".bak-hd")
    sample = sources[0] if sources else {}
    if isinstance(sample, dict):
        entry = dict(sample)
        entry["url"] = HD_URL
        if "name" in entry:
            entry["name"] = "liaoning-telecom-hd"
        # 高清源若带 telecom 标记字段则保留样本值，确保电信优先
    else:
        entry = HD_URL
    sources.insert(0, entry)
    json.dump(cfg, open(CFG, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("cfg: hd source inserted first, total sources:", len(sources))

if __name__ == "__main__":
    patch_py()
    patch_cfg()
    print("done")
