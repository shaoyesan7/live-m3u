#!/usr/bin/env python3
# iptv-list 高清补丁 v7：只补台标不动顺序分组（winner无logo→同台候选→fanmingming台标库按名映射）。
# v6：winner 后追加第二条线路（新旧保留），config 加高清源排第一。
# v6：辽宁卫视（普通版，非4K）分组改辽宁地方并排组内第一；winner 台标为空时
# 从同台候选线补台标（高清源辽宁卫视无 tvg-logo 是台标不全根因之一）。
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
MARK6 = "# HD-BACKUP-PATCH-V6"
MARK7 = "# HD-BACKUP-PATCH-V7"
OLD_GROUP_BLOCK = """        # HD-BACKUP-PATCH-V5 normalize duplicate groups to canonical framework groups
        for _gk in ("group", "group_title", "group-title", "groupTitle", "group_name", "groupname", "category", "genre"):
            _gv = e.get(_gk)
            if isinstance(_gv, str) and _gv:
                _g2 = _gv.strip().lstrip("\\u2618\\ufe0f\\U0001f4fa\\u2b50\\U0001f525\\u2728 ").strip()
                _g2 = {"央视频道": "央视", "卫视频道": "卫视",
                       "咪咕体育/直播": "咪咕体育", "辽宁频道": "辽宁地方"}.get(_g2, _g2)
                if _g2 != _gv:
                    e[_gk] = _g2
"""
OLD_LOGO_BLOCK =  """        # HD-BACKUP-PATCH-V6 fill winner logo from same-channel candidates
        _lks = ("tvg_logo", "tvg-logo", "logo", "icon", "tvg_icon")
        _logo = next((winner.get(_lk) for _lk in _lks if winner.get(_lk)), None)
        if not _logo:
            _logo = next((_x.get(_lk) for _x in es for _lk in _lks if _x.get(_lk)), None)
        if _logo:
            _lset = False
            for _lk in _lks:
                if _lk in winner:
                    if not winner[_lk]:
                        winner[_lk] = _logo
                    _lset = True
            if not _lset:
                winner["tvg_logo"] = _logo
"""
LOGO_BLOCK = """        # HD-BACKUP-PATCH-V7 fill winner logo: candidates, then logo library by name
        _lks = ("tvg_logo", "tvg-logo", "logo", "icon", "tvg_icon")
        _logo = next((winner.get(_lk) for _lk in _lks if winner.get(_lk)), None)
        if not _logo:
            _logo = next((_x.get(_lk) for _x in es for _lk in _lks if _x.get(_lk)), None)
        if not _logo:
            import re as _re, urllib.parse as _up
            _raw = ""
            for _nk in ("name", "title", "tvg_name", "tvg-name", "channel_name", "channel", "tvg_id", "tvg-id"):
                _nv = winner.get(_nk)
                if isinstance(_nv, str) and _nv.strip():
                    _raw = _nv.strip()
                    break
            _nm = _raw.lstrip("\\u2618\\ufe0f\\U0001f4fa\\u2b50\\U0001f525\\u2728 ").strip()
            _nm = _re.sub(r"[\\s\\-_]+", "", _nm)
            _nm = _re.sub(r"(高清|标清|HD|hd)$", "", _nm)
            _nm = {"辽宁影视剧": "辽宁影视", "辽宁教育青少": "辽宁青少",
                   "辽宁教育": "辽宁青少", "辽宁卫视4K": "辽宁卫视"}.get(_nm, _nm)
            _m = _re.match(r"(?i)CCTV(\\d+\\+?|4K|8K|3D)$", _nm)
            if _m:
                _nm = "CCTV" + _m.group(1).upper()
            elif _nm.upper().startswith("CCTV"):
                _nm = _nm[4:]
            if _nm:
                _logo = "https://live.fanmingming.cn/tv/" + _up.quote(_nm) + ".png"
        if _logo:
            _lset = False
            for _lk in _lks:
                if _lk in winner:
                    if not winner[_lk]:
                        winner[_lk] = _logo
                    _lset = True
            if not _lset:
                winner["tvg_logo"] = _logo
"""
GROUP_BLOCK = """        # HD-BACKUP-PATCH-V6 normalize groups; Liaoning satellite -> local group, first
        _gkeys = ("group", "group_title", "group-title", "groupTitle", "group_name", "groupname", "category", "genre")
        for _gk in _gkeys:
            _gv = e.get(_gk)
            if isinstance(_gv, str) and _gv:
                _g2 = _gv.strip().lstrip("\\u2618\\ufe0f\\U0001f4fa\\u2b50\\U0001f525\\u2728 ").strip()
                _g2 = {"央视频道": "央视", "卫视频道": "卫视",
                       "咪咕体育/直播": "咪咕体育", "辽宁频道": "辽宁地方"}.get(_g2, _g2)
                if _g2 != _gv:
                    e[_gk] = _g2
        def _hd_nm(_x):
            for _nk in ("name", "title", "tvg_name", "tvg-name", "channel_name", "channel"):
                _nv = _x.get(_nk)
                if isinstance(_nv, str) and _nv.strip():
                    return _nv.strip().lstrip("\\u2618\\ufe0f\\U0001f4fa\\u2b50\\U0001f525\\u2728 ").strip()
            return ""
        def _hd_grp(_x):
            for _gk in _gkeys:
                if isinstance(_x.get(_gk), str) and _x[_gk]:
                    return _x[_gk]
            return ""
        if _hd_nm(e) == "辽宁卫视":
            _gset = False
            for _gk in _gkeys:
                if _gk in e:
                    e[_gk] = "辽宁地方"
                    _gset = True
            if not _gset:
                e["group"] = "辽宁地方"
            _lp = [_x.get("_pos", 0) for _x in unique if _hd_grp(_x) == "辽宁地方"]
            if _lp:
                e["_pos"] = min(_lp) - 0.1
        elif _hd_grp(e) == "辽宁地方" and not any(_hd_grp(_x) == "辽宁地方" and _hd_nm(_x) != "辽宁卫视" for _x in unique):
            _sat = [_x for _x in unique if _hd_nm(_x) == "辽宁卫视"]
            for _x in _sat:
                _x["_pos"] = e.get("_pos", 0) - (0.09 if _x.get("_backup") else 0.1)
            if _sat:
                unique[:] = [_x for _x in unique if _x not in _sat] + _sat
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
                    _hd["_pos"] = _surv.get("_pos", 0) + 0.005
                    unique.append(_hd)
                e.clear()
                e.update(_surv)
                e.update(_keep)
                # HD-BACKUP-PATCH-V6 satellite backup right after winner (group-first)
                _snm = ""
                for _nk in ("name", "title", "tvg_name", "tvg-name", "channel_name", "channel"):
                    _nv = _surv.get(_nk)
                    if isinstance(_nv, str) and _nv.strip():
                        _snm = _nv.strip().lstrip("\u2618\ufe0f\U0001f4fa\u2b50\U0001f525\u2728 ").strip()
                        break
                if _snm == "辽宁卫视":
                    e["_pos"] = _surv.get("_pos", 0) + 0.01
                unique.append(e)
            continue
"""

BACKUP_BLOCK = '''        deduped.append(winner)
''' + LOGO_BLOCK + '''        # HD-BACKUP-PATCH: keep runner-up line (old SD) right after winner (HD first)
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
    if MARK7 in src:
        print("py: v7 already patched, skip")
        return
    if MARK6 in src:
        if OLD_LOGO_BLOCK.strip() not in src:
            print("py: v6 logo block mismatch, abort (no change)")
            sys.exit(1)
        shutil.copy2(PY, PY + ".bak-hd7")
        out = src.replace(OLD_LOGO_BLOCK.strip(), LOGO_BLOCK.strip(), 1)
        open(PY, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(PY, doraise=True)
        except Exception as ex:
            shutil.copy2(PY + ".bak-hd7", PY)
            print("py: syntax check failed, rolled back:", ex)
            sys.exit(1)
        print("py: upgraded to v7 ok")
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
    shutil.copy2(PY, PY + ".bak-hd6")
    out = src
    if MARK not in out:
        out = out.replace(anchor1, BACKUP_BLOCK, 1)
        out = out.replace(anchor2, NEW_BYPASS + anchor2, 1)
        out = out.replace(anchor2, GROUP_BLOCK + anchor2, 1)
    else:
        if MARK4 not in out:
            out = out.replace(OLD_BYPASS, NEW_BYPASS, 1)
            out = out.replace('            _bak["_backup"] = True\n',
                              '            _bak["_backup"] = True\n            _bak["_winner_url"] = winner.get(_uk)\n', 1)
        elif "# HD-BACKUP-PATCH-V6 satellite backup" not in out:
            # v4/v5 bypass -> v6 bypass (exact old text, built from current NEW_BYPASS minus v6 bits)
            _old_bypass = NEW_BYPASS.replace(" + 0.005\n", " + 0.25\n")
            _v6bit = _old_bypass[_old_bypass.index("                # HD-BACKUP-PATCH-V6 satellite backup"):_old_bypass.index("                unique.append(e)")]
            _old_bypass = _old_bypass.replace(_v6bit, "")
            if _old_bypass in out:
                out = out.replace(_old_bypass, NEW_BYPASS, 1)
            else:
                print("py: v4/v5 bypass text mismatch, abort (no change)")
                sys.exit(1)
        if "HD-BACKUP-PATCH-V7 fill winner logo" not in out:
            if anchor1 not in out:
                print("py: winner anchor not found, abort (no change)")
                sys.exit(1)
            out = out.replace(anchor1, anchor1 + LOGO_BLOCK, 1)
        if OLD_GROUP_BLOCK in out:
            out = out.replace(OLD_GROUP_BLOCK, GROUP_BLOCK, 1)
        elif MARK5 not in out:
            out = out.replace(anchor2, GROUP_BLOCK + anchor2, 1)
        else:
            print("py: v5 group block mismatch, abort (no change)")
            sys.exit(1)
    open(PY, "w", encoding="utf-8").write(out)
    try:
        py_compile.compile(PY, doraise=True)
    except Exception as ex:
        shutil.copy2(PY + ".bak-hd6", PY)
        print("py: syntax check failed, rolled back:", ex)
        sys.exit(1)
    print("py: upgraded to v7 ok")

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
