#!/usr/bin/env python3
# iptv-list 高清补丁 v10：央视排序移到 deduped.sort(key=sort_key) 之后物理重排
# （v9 在 unique 循环内排，被 build_playlist 末尾 sort_key 全表排序覆盖，真机未生效）。
# （v8 只改 _pos 小数未生效：输出按列表顺序，_pos 不决定顺序）。
# v8：只排央视组内顺序为标准央视序（1综合2财经3综艺4国际4欧洲4美洲
# 5体育5+6电影7军事8电视剧9纪录10科教11戏曲12社会与法13新闻14少儿15音乐16奥林匹克
# 17农业农村4K8K及数字频道），其他组不动，台标保留，备用线紧跟winner。
# v7：只补台标不动顺序分组（winner无logo→同台候选→fanmingming台标库按名映射）。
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
MARK8 = "# HD-BACKUP-PATCH-V8"
MARK9 = "# HD-BACKUP-PATCH-V9"
MARK9POST = "# HD-BACKUP-PATCH-V9-POST"
MARK10 = "# HD-BACKUP-PATCH-V10"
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

CCTV_BLOCK_V8 = """        # HD-BACKUP-PATCH-V8 sort CCTV group only into standard order
        if _hd_grp(e) == "央视" and not e.get("_backup"):
            import re as _re8
            def _hd_rank8(_x):
                _n = _re8.sub(r"[\\s\\-_]+", "", _hd_nm(_x))
                _n = _re8.sub(r"(高清|标清|HD|hd)$", "", _n)
                _named = {"风云足球": 22, "风云音乐": 23, "风云剧场": 24,
                          "第一剧场": 25, "怀旧剧场": 26, "兵器科技": 27,
                          "女性时尚": 28, "世界地理": 29, "卫生健康": 30,
                          "发现之旅": 31, "电视指南": 32, "高尔夫网球": 33,
                          "文化精品": 34, "央视台球": 35, "书画": 36,
                          "收藏天下": 37, "中学生": 38, "老故事": 39,
                          "女性": 28, "地理": 29}
                _mk = _re8.match(r"(?i)CCTV(4K|8K)$", _n)
                if _mk: return 20 if _mk.group(1).upper() == "4K" else 21
                _m = _re8.match(r"(?i)CCTV(\\d+)(\\+)?(.*)$", _n)
                if _m:
                    _num, _plus, _suf = _m.group(1), bool(_m.group(2)), _m.group(3)
                    if _num == "4":
                        if "欧洲" in _suf: return 4
                        if "美洲" in _suf: return 5
                        return 3
                    if _num == "5" and _plus: return 7
                    _base = {"1": 0, "2": 1, "3": 2, "5": 6, "6": 8, "7": 9,
                             "8": 10, "9": 11, "10": 12, "11": 13, "12": 14,
                             "13": 15, "14": 16, "15": 17, "16": 18, "17": 19}
                    if _num in _base: return _base[_num]
                    return 40
                _tail = _re8.sub(r"(?i)^CCTV", "", _n)
                _tail = _re8.sub(r"^央视", "", _tail)
                for _k, _v in _named.items():
                    if _tail == _k or _tail.startswith(_k): return _v
                _alias = {"综合": 0, "财经": 1, "综艺": 2, "国际": 3, "欧洲": 4,
                          "美洲": 5, "体育": 6, "电影": 8, "军事": 9,
                          "国防军事": 9, "电视剧": 10, "纪录": 11, "科教": 12,
                          "戏曲": 13, "社会与法": 14, "新闻": 15, "少儿": 16,
                          "音乐": 17, "奥林匹克": 18, "农业农村": 19}
                for _k, _v in _alias.items():
                    if _tail == _k or _tail.startswith(_k): return _v
                return 40
            _cctv = [_x for _x in unique if _hd_grp(_x) == "央视"]
            for _x in _cctv + [e]:
                _x.setdefault("_pos0", _x.get("_pos", 0))
            _base8 = min(_x["_pos0"] for _x in _cctv + [e])
            for _x in _cctv + [e]:
                if _x.get("_backup"):
                    _x["_pos"] = _base8 + _hd_rank8(_x) * 0.01 + 0.001
                else:
                    _x["_pos"] = _base8 + _hd_rank8(_x) * 0.01 + min(_x["_pos0"] - _base8, 900) * 0.000001
"""

CCTV_BLOCK = """        # HD-BACKUP-PATCH-V9 physically reorder CCTV subsequence in unique + permute _pos slots
        def _hd9_grp(_x):
            for _gk in ("group", "group_title", "group-title", "groupTitle", "group_name", "groupname", "category", "genre"):
                _gv = _x.get(_gk)
                if isinstance(_gv, str) and _gv.strip():
                    _g = _gv.strip().lstrip("\\u2618\\ufe0f\\U0001f4fa\\u2b50\\U0001f525\\u2728 ").strip()
                    return {"央视频道": "央视"}.get(_g, _g)
            return ""
        def _hd9_rank1(_n):
            import re as _re9
            _n = _re9.sub(r"[\\s\\-_]+", "", str(_n))
            _n = _re9.sub(r"(高清|标清|HD|hd)$", "", _n)
            _named = {"风云足球": 22, "风云音乐": 23, "风云剧场": 24,
                      "第一剧场": 25, "怀旧剧场": 26, "兵器科技": 27,
                      "女性时尚": 28, "世界地理": 29, "卫生健康": 30,
                      "发现之旅": 31, "电视指南": 32, "高尔夫网球": 33,
                      "文化精品": 34, "央视台球": 35, "书画": 36,
                      "收藏天下": 37, "中学生": 38, "老故事": 39}
            _mk = _re9.match(r"(?i)CCTV(4K|8K)$", _n)
            if _mk: return 20 if _mk.group(1).upper() == "4K" else 21
            _m = _re9.match(r"(?i)CCTV(\\d+)(\\+)?(.*)$", _n)
            if _m:
                _num, _plus, _suf = _m.group(1), bool(_m.group(2)), _m.group(3)
                if _num == "4":
                    if "欧洲" in _suf: return 4
                    if "美洲" in _suf: return 5
                    return 3
                if _num == "5" and _plus: return 7
                _base = {"1": 0, "2": 1, "3": 2, "5": 6, "6": 8, "7": 9,
                         "8": 10, "9": 11, "10": 12, "11": 13, "12": 14,
                         "13": 15, "14": 16, "15": 17, "16": 18, "17": 19}
                if _num in _base: return _base[_num]
                return 40
            _tail = _re9.sub(r"(?i)^CCTV", "", _n)
            _tail = _re9.sub(r"^央视", "", _tail)
            for _k, _v in _named.items():
                if _tail == _k or _tail.startswith(_k): return _v
            _alias = {"综合": 0, "财经": 1, "综艺": 2, "国际": 3, "欧洲": 4,
                      "美洲": 5, "体育": 6, "电影": 8, "军事": 9,
                      "国防军事": 9, "电视剧": 10, "纪录": 11, "科教": 12,
                      "戏曲": 13, "社会与法": 14, "新闻": 15, "少儿": 16,
                      "音乐": 17, "奥林匹克": 18, "农业农村": 19}
            for _k, _v in _alias.items():
                if _tail == _k or _tail.startswith(_k): return _v
            return 40
        def _hd9_rank(_x):
            _best = 40
            for _nk in ("name", "title", "tvg_name", "tvg-name", "channel_name", "channel", "tvg_id", "tvg-id"):
                _nv = _x.get(_nk)
                if isinstance(_nv, str) and _nv.strip():
                    _r = _hd9_rank1(_nv.strip().lstrip("\\u2618\\ufe0f\\U0001f4fa\\u2b50\\U0001f525\\u2728 ").strip())
                    if _r < _best: _best = _r
            return _best
        def _hd9_sort(_lst, _extra=None):
            _slots = [_i for _i, _x in enumerate(_lst) if _hd9_grp(_x) == "央视"]
            if _slots:
                _ents = [_lst[_i] for _i in _slots]
                _order = sorted(range(len(_ents)), key=lambda _j: (_hd9_rank(_ents[_j]), 1 if _ents[_j].get("_backup") else 0, _j))
                for _i, _j in zip(_slots, _order):
                    _lst[_i] = _ents[_j]
            _all = [_x for _x in _lst if _hd9_grp(_x) == "央视"]
            if _extra is not None and _hd9_grp(_extra) == "央视" and all(_extra is not _x for _x in _all):
                _all = _all + [_extra]
            if len(_all) > 1 and all(isinstance(_x.get("_pos"), (int, float)) for _x in _all):
                _poss = sorted(_x["_pos"] for _x in _all)
                _byrank = sorted(_all, key=lambda _x: (_hd9_rank(_x), 1 if _x.get("_backup") else 0))
                for _x, _p in zip(_byrank, _poss):
                    _x["_pos"] = _p
        _hd9_sort(unique, e)
"""
POST_BLOCK = """    # HD-BACKUP-PATCH-V9-POST final CCTV reorder after unique loop
    try:
        _hd9_sort(unique)
    except Exception:
        pass
"""

POST_SORT_BLOCK = """    # HD-BACKUP-PATCH-V10 final CCTV reorder AFTER deduped.sort(key=sort_key)
    try:
        _hd9_sort(deduped)
    except Exception:
        pass
"""

def _add_post_sort(out):
    if MARK10 in out:
        return out
    lines = out.splitlines(True)
    for i, ln in enumerate(lines):
        if ln.strip() == "deduped.sort(key=sort_key)":
            indent = ln[:len(ln) - len(ln.lstrip(" "))]
            block = "".join((indent + l[4:]) if l.startswith("    ") else l
                            for l in POST_SORT_BLOCK.splitlines(True))
            lines.insert(i + 1, block)
            print("py: v10 post-sort CCTV reorder inserted")
            return "".join(lines)
    print("py: deduped.sort anchor not found, abort (no change)")
    sys.exit(1)

def _add_post(out):
    if MARK9POST in out:
        return out
    lines = out.splitlines(True)
    anchor = '        kid = norm_name(e["tvg_id"])'
    idx = None
    for i, ln in enumerate(lines):
        if ln.rstrip("\n") == anchor:
            idx = i
            break
    if idx is None:
        print("py: post-loop anchor not found, in-loop reorder only")
        return out
    for j in range(idx + 1, len(lines)):
        ln = lines[j]
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        indent = len(ln) - len(ln.lstrip(" "))
        if indent <= 4:
            if ln.strip().startswith(("else:", "except", "finally:")):
                print("py: post-loop anchor unsafe, in-loop reorder only")
                return out
            lines.insert(j, POST_BLOCK)
            print("py: post-loop CCTV reorder inserted")
            return "".join(lines)
    print("py: post-loop anchor not found, in-loop reorder only")
    return out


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
                elif any(_surv.get(_gk) == "央视" for _gk in ("group", "group_title", "group-title", "groupTitle", "group_name", "groupname", "category", "genre")):
                    e["_pos"] = _surv.get("_pos", 0) + 0.001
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
    if MARK10 in src:
        print("py: v10 already patched, skip")
        return
    if MARK9 in src:
        shutil.copy2(PY, PY + ".bak-hd10")
        out = _add_post_sort(src)
        open(PY, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(PY, doraise=True)
        except Exception as ex:
            shutil.copy2(PY + ".bak-hd10", PY)
            print("py: syntax check failed, rolled back:", ex)
            sys.exit(1)
        print("py: upgraded to v10 ok")
        return
    if MARK8 in src:
        anchor2 = '        kid = norm_name(e["tvg_id"])'
        if anchor2 not in src:
            print("py: anchor not found, abort (no change)")
            sys.exit(1)
        shutil.copy2(PY, PY + ".bak-hd10")
        if CCTV_BLOCK_V8 in src:
            out = src.replace(CCTV_BLOCK_V8, CCTV_BLOCK, 1)
        else:
            out = src.replace(anchor2, CCTV_BLOCK + anchor2, 1)
        out = _add_post_sort(_add_post(out))
        open(PY, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(PY, doraise=True)
        except Exception as ex:
            shutil.copy2(PY + ".bak-hd10", PY)
            print("py: syntax check failed, rolled back:", ex)
            sys.exit(1)
        print("py: upgraded to v10 ok")
        return
    if MARK7 in src:
        anchor2 = '        kid = norm_name(e["tvg_id"])'
        if anchor2 not in src:
            print("py: anchor not found, abort (no change)")
            sys.exit(1)
        shutil.copy2(PY, PY + ".bak-hd10")
        out = src
        _sat_old = '                if _snm == "辽宁卫视":\n                    e["_pos"] = _surv.get("_pos", 0) + 0.01\n'
        _sat_new = _sat_old + '                elif any(_surv.get(_gk) == "央视" for _gk in ("group", "group_title", "group-title", "groupTitle", "group_name", "groupname", "category", "genre")):\n                    e["_pos"] = _surv.get("_pos", 0) + 0.001\n'
        if _sat_old in out and "央视\" for _gk" not in out:
            out = out.replace(_sat_old, _sat_new, 1)
        out = out.replace(anchor2, CCTV_BLOCK + anchor2, 1)
        out = _add_post_sort(_add_post(out))
        open(PY, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(PY, doraise=True)
        except Exception as ex:
            shutil.copy2(PY + ".bak-hd10", PY)
            print("py: syntax check failed, rolled back:", ex)
            sys.exit(1)
        print("py: upgraded to v10 ok")
        return
    if MARK6 in src:
        if OLD_LOGO_BLOCK.strip() not in src:
            print("py: v6 logo block mismatch, abort (no change)")
            sys.exit(1)
        shutil.copy2(PY, PY + ".bak-hd10")
        out = src.replace(OLD_LOGO_BLOCK.strip(), LOGO_BLOCK.strip(), 1)
        _a2 = '        kid = norm_name(e["tvg_id"])'
        if _a2 not in out:
            print("py: anchor not found, abort (no change)")
            sys.exit(1)
        _sat_old = '                if _snm == "辽宁卫视":\n                    e["_pos"] = _surv.get("_pos", 0) + 0.01\n'
        _sat_new = _sat_old + '                elif any(_surv.get(_gk) == "央视" for _gk in ("group", "group_title", "group-title", "groupTitle", "group_name", "groupname", "category", "genre")):\n                    e["_pos"] = _surv.get("_pos", 0) + 0.001\n'
        if _sat_old in out:
            out = out.replace(_sat_old, _sat_new, 1)
        out = out.replace(_a2, CCTV_BLOCK + _a2, 1)
        out = _add_post_sort(_add_post(out))
        open(PY, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(PY, doraise=True)
        except Exception as ex:
            shutil.copy2(PY + ".bak-hd10", PY)
            print("py: syntax check failed, rolled back:", ex)
            sys.exit(1)
        print("py: upgraded to v10 ok")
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
    shutil.copy2(PY, PY + ".bak-hd10")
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
    if MARK9 not in out:
        out = out.replace(anchor2, CCTV_BLOCK + anchor2, 1)
    out = _add_post_sort(_add_post(out))
    open(PY, "w", encoding="utf-8").write(out)
    try:
        py_compile.compile(PY, doraise=True)
    except Exception as ex:
        shutil.copy2(PY + ".bak-hd10", PY)
        print("py: syntax check failed, rolled back:", ex)
        sys.exit(1)
    print("py: upgraded to v10 ok")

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
