#!/usr/bin/env python3
# iptv-list 补丁 v3：加 jackTV 源 + 输出透传 KODIPROP（ClearKey 密钥）。
# 原理：合并/去重/频道组框架不动；rebuild 写完表后，按 URL 精确匹配
# 把 jackTV 原表里该线路的 #KODIPROP 行插回输出表对应 URL 前一行。
# 幂等、自动备份 .bak-jack、语法失败自动回滚。
import json, os, py_compile, shutil, sys

BASE = sys.argv[1] if len(sys.argv) > 1 else "/mnt/sda4/iptv-list"
PYF = os.path.join(BASE, "iptv_list.py")
CFG = os.path.join(BASE, "config.json")
JACK_URL = "https://php.946985.filegear-sg.me/jackTV.m3u"
URL_KEYS = ("url", "address", "link", "stream", "href", "src", "playlist", "m3u")
MARK = "# JACKTV-KODIPROP-PATCH"

HELPER = '''
# JACKTV-KODIPROP-PATCH: re-inject KODIPROP lines into output playlist(s)
def _kodiprop_inject():
    import glob as _glob, os as _os, ssl as _ssl, urllib.request as _rq
    try:
        _ctx = _ssl._create_unverified_context()
        _req = _rq.Request("https://php.946985.filegear-sg.me/jackTV.m3u",
                           headers={"User-Agent": "Mozilla/5.0"})
        _raw = _rq.urlopen(_req, timeout=20, context=_ctx).read().decode("utf-8", "ignore")
    except Exception as _e:
        print("kodiprop: fetch jackTV failed", _e)
        return
    _map, _pend = {}, []
    for _ln in _raw.splitlines():
        _s = _ln.strip()
        if _s.startswith("#KODIPROP:"):
            _pend.append(_s)
        elif _s and not _s.startswith("#"):
            if _pend:
                _map[_s] = list(_pend)
            _pend = []
        elif _s.startswith("#EXTINF"):
            _pend = []
    if not _map:
        print("kodiprop: no KODIPROP in jackTV")
        return
    _here = _os.path.dirname(_os.path.abspath(__file__))
    for _path in _glob.glob(_os.path.join(_here, "*.m3u")):
        try:
            _lines = open(_path, encoding="utf-8", errors="ignore").read().splitlines()
        except Exception:
            continue
        _out, _hit = [], 0
        for _ln in _lines:
            _s = _ln.strip()
            if _s in _map and not (_out and _out[-1].strip().startswith("#KODIPROP:")):
                _out.extend(_map[_s]); _hit += 1
            _out.append(_ln)
        if _hit:
            open(_path, "w", encoding="utf-8").write("\\n".join(_out) + "\\n")
            print("kodiprop: injected", _hit, "into", _os.path.basename(_path))

'''

def patch_py():
    src = open(PYF, encoding="utf-8").read()
    if MARK in src:
        print("py: already patched, skip"); return
    lines = src.splitlines(True)
    # helper 插在顶部 import 块之后
    ins = 0
    for i, ln in enumerate(lines[:60]):
        if ln.startswith(("import ", "from ")):
            ins = i + 1
    if ins == 0:
        print("py: import block not found, abort"); sys.exit(1)
    # hook: rebuild OK 日志行之前调用
    hook = None
    for i, ln in enumerate(lines):
        if "rebuild OK" in ln:
            hook = i; break
    if hook is None:
        print("py: rebuild OK anchor not found, abort (no change)"); sys.exit(1)
    indent = lines[hook][:len(lines[hook]) - len(lines[hook].lstrip())]
    if not os.path.exists(PYF + ".bak-jack"):
        shutil.copy2(PYF, PYF + ".bak-jack")
    lines.insert(hook, indent + "try:\n" + indent + "    _kodiprop_inject()\n"
                 + indent + "except Exception as _ke:\n"
                 + indent + "    print('kodiprop inject failed', _ke)\n")
    lines.insert(ins, HELPER)
    open(PYF, "w", encoding="utf-8").write("".join(lines))
    try:
        py_compile.compile(PYF, doraise=True)
    except Exception as ex:
        shutil.copy2(PYF + ".bak-jack", PYF)
        print("py: syntax check failed, rolled back:", ex); sys.exit(1)
    print("py: patched ok")

def patch_cfg():
    cfg = json.load(open(CFG, encoding="utf-8"))
    sources = None
    if isinstance(cfg, dict):
        for k in ("sources", "source", "playlists", "urls"):
            if isinstance(cfg.get(k), list):
                sources = cfg[k]; break
    elif isinstance(cfg, list):
        sources = cfg
    if sources is None:
        print("cfg: sources list not found"); sys.exit(1)
    def urls_of(s):
        return [str(s[k]) for k in URL_KEYS if s.get(k)] if isinstance(s, dict) else [str(s)]
    if any("946985" in u for s in sources for u in urls_of(s)):
        print("cfg: jackTV already present, total sources:", len(sources)); return
    if not os.path.exists(CFG + ".bak-jack"):
        shutil.copy2(CFG, CFG + ".bak-jack")
    sample = sources[0] if sources else {}
    if isinstance(sample, dict):
        entry = dict(sample)
        for k in URL_KEYS:
            if k in entry:
                entry[k] = JACK_URL
        entry["url"] = JACK_URL
        if "name" in entry:
            entry["name"] = "jackTV"
    else:
        entry = JACK_URL
    # 排第二：第一仍是辽宁高清源，频道组顺序框架不动
    sources.insert(min(1, len(sources)), entry)
    json.dump(cfg, open(CFG, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("cfg: jackTV inserted second, total sources:", len(sources))

if __name__ == "__main__":
    patch_py(); patch_cfg(); print("done")
