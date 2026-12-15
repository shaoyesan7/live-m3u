#!/usr/bin/env python3
# iptv-list 高清补丁 v4：winner 后追加第二条线路（新旧保留），config 加高清源排第一。
# v4 根因修复：tvg-id 去重删掉的 winner，其备用线旧版绕过检查存活，
# 把被删 winner 的分组（如央视）与存活 winner 分组（央视频道）并存成双分组。
# v4：备用线必须挂到存活 winner 名下，名字/分组/tvg-id 全抄存活 winner，
# 只保留备用线自己的 url/catchup；找不到存活 winner 就丢弃备用线。
# 幂等：重复运行不重复打。自动备份 .bak-hd，语法检查失败自动回滚。
import json, py_compile, shutil, sys, os

BASE = sys.argv[1] if len(sys.argv) > 1 else "/mnt/sda4/iptv-list"
PY = os.path.join(BASE, "iptv_list.py")
CFG = os.path.join(BASE, "config.json")
# v2: 固定提交号地址，绕开 jsDelivr 分支缓存（旧缓存曾给出 118 条旧表）
HD_URL = "https://cdn.jsdelivr.net/gh/shaoyesan7/live-m3u@1342244422d29f6b5e62ff1efe4ab32dd26e2ed9/liaoning-telecom-hd.m3u"
URL_KEYS = ("url", "address", "link", "stream", "href", "src", "playlist", "m3u")
MARK = "# HD-BACKUP-PATCH"

MARK4 = "# HD-BACKUP-PATCH-V4"
OLD_BYPASS = ('        if e.get("_backup"):  # HD-BACKUP-PATCH bypass tvg-id unique\n'
              '            unique.append(e)\n'
              '            continue\n')
NEW_BYPASS = """        if e.get("_backup"):  # HD-BACKUP-PATCH-V4 attach to surviving winner
            _kid = norm_name(e["tvg_id"])
            _surv = None
            for _x in reversed(unique):
                if _x.get("_backup"):
                    continue
                if _x.get("tvg_id") == e.get("tvg_id") or norm_name(_x.get("tvg_id", "")) == _kid:
                    _surv = _x
                    break
            if _surv is not None:
                _keep = {k: e[k] for k in ("url", "address", "link", "stream",
                          "catchup", "catchup_source", "catchup-source",
                          "_backup", "_pos", "_winner_url") if k in e}
                _wu = _keep.pop("_winner_url", None)
                _uk2 = next((k for k in ("url", "address", "link", "stream") if _keep.get(k)), "url")
                if _wu and _wu != _surv.get(_uk2) and all(_x.get(_uk2) != _wu for _x in unique):
                    _hd = dict(_surv)
                    _hd[_uk2] = _wu
                    _hd["_backup"] = True
                    _hd["_pos"] = _surv.get("_pos", 0) + 0.25
                    unique.append(_hd)
                e.clear()
                e.update(_surv)
                e.update(_keep)
                unique.append(e)
            continue
"""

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
            _bak["_winner_url"] = winner.get(_uk)
            _bak["_pos"] = winner.get("_pos", 0) + 0.5
            deduped.append(_bak)
'''

def patch_py():
    src = open(PY, encoding="utf-8").read()
    if MARK4 in src:
        print("py: v4 already patched, skip")
        return
    if MARK in src:
        # v1/v2 已打：只换备用线绕过去重段为 v4 挂存活 winner 逻辑
        if OLD_BYPASS not in src:
            print("py: old bypass not found, abort (no change)")
            sys.exit(1)
        if not os.path.exists(PY + ".bak-hd4"):
            shutil.copy2(PY, PY + ".bak-hd4")
        out = src.replace(OLD_BYPASS, NEW_BYPASS, 1)
        out = out.replace('            _bak["_backup"] = True\n',
                          '            _bak["_backup"] = True\n            _bak["_winner_url"] = winner.get(_uk)\n', 1)
        open(PY, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(PY, doraise=True)
        except Exception as ex:
            shutil.copy2(PY + ".bak-hd4", PY)
            print("py: syntax check failed, rolled back:", ex)
            sys.exit(1)
        print("py: upgraded to v4 ok")
        return
    anchor1 = "        deduped.append(winner)\n"
    anchor2 = '        kid = norm_name(e["tvg_id"])'
    if anchor1 not in src or anchor2 not in src:
        print("py: anchor not found, abort (no change)")
        sys.exit(1)
    if not os.path.exists(PY + ".bak-hd"):
        shutil.copy2(PY, PY + ".bak-hd")
    out = src.replace(anchor1, BACKUP_BLOCK, 1)
    bypass = NEW_BYPASS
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
