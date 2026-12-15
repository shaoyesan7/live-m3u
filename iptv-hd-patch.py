#!/usr/bin/env python3
# iptv-list 高清补丁：winner 后追加第二条线路（新旧保留），config 加高清源排第一。
# 幂等：重复运行不重复打。自动备份 .bak-hd，语法检查失败自动回滚。
import json, py_compile, shutil, sys, os

BASE = sys.argv[1] if len(sys.argv) > 1 else "/mnt/sda4/iptv-list"
PY = os.path.join(BASE, "iptv_list.py")
CFG = os.path.join(BASE, "config.json")
# v2: 固定提交号地址，绕开 jsDelivr 分支缓存（旧缓存曾给出 118 条旧表）
HD_URL = "https://cdn.jsdelivr.net/gh/shaoyesan7/live-m3u@1342244422d29f6b5e62ff1efe4ab32dd26e2ed9/liaoning-telecom-hd.m3u"
URL_KEYS = ("url", "address", "link", "stream", "href", "src", "playlist", "m3u")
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
    def urls_of(s):
        if isinstance(s, dict):
            return [str(s[k]) for k in URL_KEYS if s.get(k)]
        return [str(s)]
    def fix_entry(entry):
        # v2 根因修复：样本若用 address/link 等字段存地址，v1 只写 url，
        # 脚本仍读旧字段拉到旧电信源（118 条）。所有地址字段统一改高清地址。
        if isinstance(entry, dict):
            for k in URL_KEYS:
                if k in entry:
                    entry[k] = HD_URL
            entry["url"] = HD_URL
            if "name" in entry:
                entry["name"] = "liaoning-telecom-hd"
            return entry
        return HD_URL
    existing = [s for s in sources if any("liaoning-telecom-hd" in u for u in urls_of(s))
                or (isinstance(s, dict) and s.get("name") == "liaoning-telecom-hd")]
    if not os.path.exists(CFG + ".bak-hd2"):
        shutil.copy2(CFG, CFG + ".bak-hd2")
    if existing:
        entry = fix_entry(existing[0])
        sources.remove(existing[0])
        sources.insert(0, entry)
        print("cfg: hd source repaired and moved first, total sources:", len(sources))
    else:
        sample = sources[0] if sources else {}
        entry = fix_entry(dict(sample)) if isinstance(sample, dict) else HD_URL
        sources.insert(0, entry)
        print("cfg: hd source inserted first, total sources:", len(sources))
    if isinstance(entry, dict):
        print("cfg: hd entry keys:", sorted(entry.keys()))
    json.dump(cfg, open(CFG, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

if __name__ == "__main__":
    patch_py()
    patch_cfg()
    print("done")
