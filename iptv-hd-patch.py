#!/usr/bin/env python3
# iptv-list 高清补丁 v5：winner 后追加第二条线路（新旧保留），config 加高清源排第一。
# v4：备用线挂存活 winner 名下，名字/分组/tvg-id 全抄存活 winner。
# v5 根因修复：真机 v4 后央视24+央视频道32 双分组仍在——同台不同 tvg-id
# （如 CCTV1 / CCTV-1）时两组 winner 都存活，v4 挂靠逻辑管不到。
# v5：输出前同台归一分组映射回原框架分组（央视频道→央视、卫视频道→卫视、
# 咪咕体育/直播→咪咕体育、辽宁频道→辽宁地方），备用线随存活组。
# 幂等：重复运行不重复打。自动备份，语法检查失败自动回滚。
import json, py_compile, shutil, sys, os

BASE = sys.argv[1] if len(sys.argv) > 1 else "/mnt/sda4/iptv-list"
PY = os.path.join(BASE, "iptv_list.py")
CFG = os.path.join(BASE, "config.json")
# v2: 固定提交号地址，绕开 jsDelivr 分支缓存（旧缓存曾给出 118 条旧表）
HD_URL = "https://cdn.jsdelivr.net/gh/shaoyesan7/live-m3u@1342244422d29f6b5e62ff1efe4ab32dd26e2ed9/liaoning-telecom-hd.m3u"
URL_KEYS = ("url", "address", "link", "stream", "href", "src", "playlist", "m3u")
MARK = "# HD-BACKUP-PATCH"

MARK4 = "# HD-BACKUP-PATCH-V4"
MARK5 = "# HD-BACKUP-PATCH-V5"
GROUP_BLOCK = """        # HD-BACKUP-PATCH-V5 normalize duplicate groups to canonical framework groups
        for _gk in ("group", "group_title", "group-title", "groupTitle", "group_name", "groupname", "category", "genre"):
            _gv = e.get(_gk)
            if isinstance(_gv, str) and _gv:
                _g2 = _gv.strip().lstrip("\\u2618\\ufe0f\\U0001f4fa\\u2b50\\U0001f525\\u2728 ").strip()
                _g2 = {"央视频道": "央视", "卫视频道": "卫视",
                       "咪咕体育/直播": "咪咕体育", "辽宁频道": "辽宁地方"}.get(_g2, _g2)
                if _g2 != _gv:
                    e[_gk] = _g2
"""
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
    if MARK5 in src:
        print("py: v5 already patched, skip")
        return
    anchor1 = "        deduped.append(winner)\n"
    anchor2 = '        kid = norm_name(e["tvg_id"])'
    if anchor2 not in src:
        print("py: anchor not found, abort (no change)")
        sys.exit(1)
    if MARK not in src and anchor1 not in src:
        print("py: anchor not found, abort (no change)")
        sys.exit(1)
    if MARK in src and MARK4 not in src and OLD_BYPASS not in src:
        print("py: old bypass not found, abort (no change)")
        sys.exit(1)
    if not os.path.exists(PY + ".bak-hd5"):
        shutil.copy2(PY, PY + ".bak-hd5")
    out = src
    if MARK not in out:
        out = out.replace(anchor1, BACKUP_BLOCK, 1)
        out = out.replace(anchor2, NEW_BYPASS + anchor2, 1)
    elif MARK4 not in out:
        out = out.replace(OLD_BYPASS, NEW_BYPASS, 1)
        out = out.replace('            _bak["_backup"] = True\n',
                          '            _bak["_backup"] = True\n            _bak["_winner_url"] = winner.get(_uk)\n', 1)
    out = out.replace(anchor2, GROUP_BLOCK + anchor2, 1)
    open(PY, "w", encoding="utf-8").write(out)
    try:
        py_compile.compile(PY, doraise=True)
    except Exception as ex:
        shutil.copy2(PY + ".bak-hd5", PY)
        print("py: syntax check failed, rolled back:", ex)
        sys.exit(1)
    print("py: upgraded to v5 ok")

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
