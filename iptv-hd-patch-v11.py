#!/usr/bin/env python3
# iptv-list 高清补丁 v11：在 v10 定版基础上并入辽宁电信华为源候选（Long1982A/lntv，
# 2026-12-17 云影空蒙真机实测 148 台仅辽宁移动电视播不了、其余可播带回放）。
# v11 做法：不把华为源整表加进 config（118 台地址与现表完全相同，整表加会带入
# 双分组与死台辽宁移动电视）；只内嵌候选 26 台，在 deduped.sort(key=sort_key)
# 之后、v10 央视重排之前按锚点注入 deduped：
# - 升级台（丹东新闻综合、老故事）电信线插到原台第一条之前，旧线保留作备用紧跟；
# - 9 个卫视4K 并入各自卫视台名下作第一线（同名多线，播放首选 4K，旧线备用）；丹东生活紧跟丹东新闻综合组之后，
#   营口公共紧跟营口新闻综合、阜新教育紧跟阜新综合，辽宁两台广播放辽宁地方组末尾；
# - 睛彩/国学/证券/百姓健康进央视数字尾部（CGTN 之前），CETV4 放央视组末尾；
# - 嘉佳卡通进其他频道卡通台之后，聚鲨/优购物进其他频道购物台之后；
# - 辽宁移动电视明确排除，并移除现表中同一死地址的「辽宁移动」条目；
# - 已有台名的新增项自动跳过、地址已存在的自动跳过，重复运行不重复加。
# 4K 全要（2026-12-17 09:13 用户真机确认比 1080P 清晰）：华为源 12 台 4K 全并入，
# 9 个卫视4K 并入对应卫视作第一线，CCTV-4K 电信线排 CCTV4K 第一线（央视组
# 17 之后 4K/8K 区），CCTV16-4K/欢笑剧场4K 现表已有同地址线则不重复加。
# 辽宁卫视4K 不在华为源里（在中兴源）；2026-12-17 09:29 用户要求同样合并：
# 按台名在 deduped 里找辽宁卫视4K 条目（与所在分组无关），取其地址作辽宁卫视
# 第一线（台标/分组沿用辽宁卫视、原有回看参数照搬、无则不造），独立台条目移除；
# 辽宁卫视仍辽宁地方组第一，不挪组。找不到辽宁卫视4K 则跳过不报错；幂等。
# 市级台电信化（2026-12-17 用户拍板）：沈阳/营口新闻综合、阜新综合、丹东新闻综合
# 电信线排第一；其余市级台华为源无对应线，保持原样。
# 卫视组行政级别排序（2026-12-17 09:31 用户要求，只动卫视组内部，其他组不动；
# 09:35 再改：原第三档计划单列市与第五档省级专业/其他合并为一档；
# 09:39 再改：合并档与港澳台档交换位置，合并档为第三档、港澳台为第四档）：
# 第一档直辖市：北京、天津、东方（上海，上海卫视同城紧跟其后）、重庆；
# 第二档省/自治区卫视按区划代码序：河北、山西、内蒙古、辽宁（09:35 用户要求
#   卫视组也增加辽宁卫视，与辽宁地方组第一的辽宁卫视同线两处都有，4K 线第一）、
#   吉林、黑龙江、江苏、浙江、安徽、东南（=福建）、江西、山东、河南、湖北、
#   湖南、广东、广西、海南、四川、贵州、云南、西藏（藏语紧跟）、陕西、甘肃、
#   青海、宁夏、新疆（兵团紧跟其后）；
# 第三档计划单列市+省级专业/其他合并档，按所属省区划序：蒙语（内蒙古）、
#   延边（吉林）、山东教育、厦门（福建）、南方/珠江/大湾区/深圳（广东，
#   同省内省级专业台在前、计划单列市深圳在后）、三沙（海南）、康巴（四川）、
#   陕西农林/农林（陕西）、安多（青海）；大连/宁波/青岛若有同档按所属省插入；
# 第四档港澳台及境外华语：香港、凤凰、凤凰台、澳门、澳亚、莲花、海峡、
#   福建海峡、人间、星空。
# 同台多线整组移动、线序不变（4K 第一线保持）；未知新台保持相对顺序排卫视组末尾。
# 分组序修复（2026-12-17 09:54 真机：央视/卫视被挤到最后）：块首捕获原分组
# 首现序，块尾按捕获序稳定 regroup + 全表 _pos 单调重assign，组内顺序不变；
# 卫视台名归一剥 4K/括号后缀与上海东方卫视等异名，防东方/上海掉组尾。
# 分组强制序（2026-12-17 10:09 真机：捕获首现序本身央视/卫视垫底、恢复无效）：
# 显式强制央视第一、卫视第二、辽宁地方第三，其余分组保持相对序排后，
# 异名央视频道/卫视频道/辽宁频道都认；央视组内序在 HW11 块内重排，
# CCTV4K真4K 等异名认 4K 档排 17 后，CCTV-4欧洲/美洲紧跟 CCTV-4 国际。
# 串台修复（2026-12-17 10:08 真机：辽宁卫视 5 线中 3 条是丹东生活/营口公共/
# 阜新教育）：新增台克隆组内首条模板（辽宁地方首条=辽宁卫视）时只改了已知
# name/tvg_id 键，模板其余身份字段（如 tvgId/channel_id）残留辽宁卫视，播放器
# 按 tvg-id 合并成辽宁卫视多线路。修复：新增台身份全字段 scrub（模板身份值
# 逐字段替换+已知身份键全设）、模板优先锚点台、卫视组辽宁克隆过滤新增台地址、
# 辽宁卫视4K 在 deduped 无独立条目时（与辽宁卫视同 tvg-id 被去重）硬注入
# 中兴 4K 线作第一线。标记 HW11-NOCROSS-20261217。
# 辽宁卫视线序（2026-12-17 10:34 真机：中兴 9360 线超时播不了；10:38 用户
# 亲口：他家光猫华为、中兴线永远用不了，彻底删除不留备用）：电信高清第一
# （带回看）、原备用其后，辽宁地方与卫视组两份一致，独立辽宁卫视4K 不出现；
# 全表排查中兴平台地址（10.255.129.26 / ZTE_EPG16）一律删除。
# 新增台存活修复（2026-12-17 10:32 真机：丹东生活/营口公共/阜新教育消失）：
# nocross 版克隆锚点台模板，锚点身份字段中非台名值（数字 id、拼音 _key/kid、
# 异名 epg_id 等）scrub 漏掉，下游输出按身份去重合并把新增台吞掉；其余新增台
# 克隆组首条模板的都存活。修复：新增/缺失升级台模板改回组内首条（已真机证明
# 能存活到输出），身份 scrub 加强（id 类键无条件设本台名、含模板台名子串的
# 字段替换、删 _winner_url），块尾打印新增台存活计数自检。标记 HW11-FINAL-20261217。
# 央视顺序新定版（2026-12-17 10:47-10:53 用户亲口）：CCTV4K真4K 央视组第一位、
# 注入 CCTV8K 紧随其后、CCTV-1 第三；CCTV-16 4K奥林匹克放 CCTV-15 后面
# （15→16 4K→16→17）；央视台球放风云足球后面。标记 HW11-CCTVORDER-20261217。
# 用户未部署 final 版，盒子仍 nocross 版，本版整块替换兼容 nocross→新版。
# 台标同步（2026-12-17 11:16 真机：卫视组辽宁卫视有台标、辽宁地方组同台
# 无台标）：旧 _set_logo11 只写条目已存在的台标字段，两份条目字段集不同
# （一份只有 tvg-logo、一份有 logo），输出读的字段仍为空。修复：台标全
# 字段无条件写入（tvg_logo/tvg-logo/logo/icon/logo_url/image 等一并）；
# 块尾同台台标同步——按归一台名分组，任一线有台标则全台所有条目补同一
# 张（辽宁卫视优先用卫视组那张），v11 动过的台逐台核非空且一致并打印
# 自检日志。标记 HW11-LOGOSYNC-20261217，整块替换兼容 cctvorder 版。
# 台标补齐+删台（2026-12-17 11:34 真机：辽宁地方辽宁卫视仍无台标、
# CCTV-1综合无台标）：根因是同步只在同台已有台标或映射表有图时才补，
# CCTV-1综合不在映射表、全台条目台标为空时无图可补；辽宁卫视映射图
# 只填空不覆盖，条目上残留的坏/空台标字段赢过映射。修复：央视/卫视/
# 辽宁地方三组台标映射扩全（CCTV数字台派生 fanmingming CCTV数字.png、
# 卫视派生台名图、辽宁地方实查图，2026-12-17 HEAD 实查 200），
# 辽宁卫视/CCTV1 强制覆盖全字段同图，块尾按输出口径审计三组每台
# winner（非 backup 首条）tvg-logo 非空并打印缺失名单。
# 删 CCTV8K（用户实测无法播放）：取消注入、全表删除，央视开头恢复
# CCTV4K真4K 第一、CCTV-1 第二，新增台 15/15、注入项 32/32。
# 删 1905电影网：全表删除（含 1905电影/1905 异名），打印删除计数。
# 标记 HW11-LOGOFIX-20261217，整块替换兼容 logosync 版。
# 存活+台标域名修复（2026-12-17 11:59/12:02 真机：新增台 alive 8/15，
# 辽宁(之声)综合广播/辽宁交通广播/睛彩竞技/睛彩青少/睛彩篮球/国学频道/
# 嘉佳卡通缺失；辽宁地方辽宁卫视仍无台标且日志 winner missing=[]）：
# 根因一：这 7 台盒子里已有同名/异名条目（或同地址挂别名），旧逻辑
# 「同名已存在/地址已存在就跳过注入」，注入项从未落表，alive 按
# 台名+电信地址核自然缺失。修复：新增台不再跳过——已有同名/异名/
# 同地址条目直接接管改名归一（身份全字段=本台名、分组改目标组、
# 地址换电信线、移到锚点位），其余同台条目改名作备用线；无已有
# 条目才克隆注入。保证 15/15 且不重复成台、不串台。
# 根因二：台标强制图用了 live.fanmingming.cn，用户网络/播放器取不到
# （同组 xn--rgv465a.top 的图正常显示，卫视组辽宁卫视原图即该域名）。
# 修复：辽宁卫视/CCTV数字/卫视派生/睛彩等映射图改 xn--rgv465a.top
# 同名图（2026-12-17 HEAD 实查 200），辽宁地方份与卫视组份同一 URL；
# 审计改全线每条（含 backup）台标非空，不再只查 winner。
# 标记 HW11-ALIVEFIX-20261217，整块替换兼容 logofix 版。
# CCTV16 排位+数字台台标修复（2026-12-17 12:05 真机截图：CCTV-15 后
# 直接 CCTV-17，CCTV-16 4K奥林匹克排到老故事后 036 位；卫生健康/
# 发现之旅/央视文化精品/CCTV中学生/证券服务/百姓健康无台标）：
# 根因一：HW11 块后旧 V9 _hd9_sort(deduped) 还会再排一遍央视，它的
# rank 表没有睛彩/国学/证券/百姓（全 40），且归一化删连字符/空格后
# CCTV-16 4K 变 CCTV164K，正则 CCTV(\\d+) 贪婪吃成 164 台给 40，
# 稳定排序把 16 4K 甩到老故事(39)
# 后、证券前，与截图位置吻合；普通 CCTV-16奥林匹克又被「奥林匹克」
# 条件误给 17.5 与 4K 台同 rank。修复：HW11 rank 与盒子旧
# _hd9_rank1/_hd_rank8 一并改稳健版（数字限 \\d{1,2} 防 16+4K 黏连、
# 剥 CCTV 前任意前缀、只有带 4K
# 的 16 给 17.5、普通 16 给 18、数字尾部表补全 39.1-39.8），
# patch_py 整段重写旧 rank 函数体，两处排序口径一致不再打架。
# 根因二：数字台台标派生只填空不覆盖，条目残留坏图（如
# CCTV中学生.png 实查 404、fanmingming 图）赢过派生图；央视文化精品
# 带「央视」前缀派生没认。修复：央视组派生图强制覆盖、同步优先派生、
# 剥央视前缀、六台映射补全（xn-- 同名图 2026-12-17 HEAD 实查 200：
# 卫生健康/发现之旅/文化精品/中学生/证券服务/百姓健康），未知央视台
# 用 CCTV-1.png 通用图兜底，全线审计含这些台。
# 标记 HW11-CCTV16FIX-20261217，整块替换兼容 logofix/alivefix 版。
# v10：央视排序移到 deduped.sort(key=sort_key) 之后物理重排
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
MARK11 = "# HD-BACKUP-PATCH-V11"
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
                if "CCTV" in _n.upper(): _n = _n[_n.upper().index("CCTV"):]
                _named = {"风云足球": 22, "风云音乐": 23, "风云剧场": 24,
                          "第一剧场": 25, "怀旧剧场": 26, "兵器科技": 27,
                          "女性时尚": 28, "世界地理": 29, "卫生健康": 30,
                          "发现之旅": 31, "电视指南": 32, "高尔夫网球": 33,
                          "文化精品": 34, "央视台球": 22.5, "台球": 22.5, "书画": 36,
                          "收藏天下": 37, "中学生": 38, "老故事": 39, "睛彩竞技": 39.1, "睛彩青少": 39.2, "睛彩篮球": 39.3, "国学频道": 39.4, "证券服务": 39.5, "百姓健康": 39.6,
                          "女性": 28, "地理": 29}
                _mk = _re8.match(r"(?i)CCTV(4K|8K)(真4K|真8K|超高清)?$", _n)
                if _mk: return -2 if _mk.group(1).upper() == "4K" else -1
                _m = _re8.match(r"(?i)CCTV(\\d{1,2})(\\+)?(.*)$", _n)
                if _m:
                    _num, _plus, _suf = _m.group(1), bool(_m.group(2)), _m.group(3)
                    if _num == "4":
                        if "欧洲" in _suf: return 4
                        if "美洲" in _suf: return 5
                        return 3
                    if _num == "16" and "4K" in _suf.upper(): return 17.5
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
                if _tail.upper().startswith("CGTN"): return 39.7
                if _tail.upper() == "CETV4": return 39.8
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
            if "CCTV" in _n.upper(): _n = _n[_n.upper().index("CCTV"):]
            _named = {"风云足球": 22, "风云音乐": 23, "风云剧场": 24,
                      "第一剧场": 25, "怀旧剧场": 26, "兵器科技": 27,
                      "女性时尚": 28, "世界地理": 29, "卫生健康": 30,
                      "发现之旅": 31, "电视指南": 32, "高尔夫网球": 33,
                      "文化精品": 34, "央视台球": 22.5, "台球": 22.5, "书画": 36,
                      "收藏天下": 37, "中学生": 38, "老故事": 39, "睛彩竞技": 39.1, "睛彩青少": 39.2, "睛彩篮球": 39.3, "国学频道": 39.4, "证券服务": 39.5, "百姓健康": 39.6}
            _mk = _re9.match(r"(?i)CCTV(4K|8K)(真4K|真8K|超高清)?$", _n)
            if _mk: return -2 if _mk.group(1).upper() == "4K" else -1
            _m = _re9.match(r"(?i)CCTV(\\d{1,2})(\\+)?(.*)$", _n)
            if _m:
                _num, _plus, _suf = _m.group(1), bool(_m.group(2)), _m.group(3)
                if _num == "4":
                    if "欧洲" in _suf: return 4
                    if "美洲" in _suf: return 5
                    return 3
                if _num == "16" and "4K" in _suf.upper(): return 17.5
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
            if _tail.upper().startswith("CGTN"): return 39.7
            if _tail.upper() == "CETV4": return 39.8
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

HW11_EXTRA_UPGRADES = True  # 市级台电信化已启用（2026-12-17 用户拍板）
HW11_DEAD_URL = 'http://10.255.128.136/PLTV/88888888/224/3221226257/10000100000000060000000000801415_0.smil/index.m3u8?fmt=ts2hls'
HW11_DATA = [('CCTV-4K超高清', '央视', 'upgrade', 'CCTV4K', 'http://10.255.128.136/PLTV/88888888/224/3221226293/10000100000000060000000001081237_0.smil/index.m3u8?fmt=ts2hls'), ('CCTV16-4K奥林匹克频道', '央视', 'upgrade', 'CCTV-16 4K奥林匹克', 'http://10.255.128.136/PLTV/88888888/224/3221226219/10000100000000060000000000712172_0.smil/index.m3u8?fmt=ts2hls'), ('欢笑剧场4K', '其他频道', 'upgrade', '4K欢笑剧场', 'http://10.255.128.136/PLTV/88888888/224/3221226186/10000100000000060000000000602976_0.smil/index.m3u8?fmt=ts2hls'), ('丹东新闻综合', '辽宁地方', 'upgrade', '', 'http://10.255.128.136/PLTV/88888888/224/3221225840/10000100000000060000000000411750_0.smil/index.m3u8?fmt=ts2hls'), ('老故事', '央视', 'upgrade', 'CCTV老故事', 'http://10.255.128.136/PLTV/88888888/224/3221226187/10000100000000060000000000635100_0.smil/index.m3u8?fmt=ts2hls'), ('四川卫视4K', '卫视', 'upgrade', '四川卫视', 'http://10.255.128.136/PLTV/88888888/224/3221226294/372318963.smil/index.m3u8?fmt=ts2hls'), ('北京卫视4K', '卫视', 'upgrade', '北京卫视', 'http://10.255.128.136/PLTV/88888888/224/3221226331/371683288.smil/index.m3u8?fmt=ts2hls'), ('广东卫视4K', '卫视', 'upgrade', '广东卫视', 'http://10.255.128.136/PLTV/88888888/224/3221226328/371885099.smil/index.m3u8?fmt=ts2hls'), ('深圳卫视4K', '卫视', 'upgrade', '深圳卫视', 'http://10.255.128.136/PLTV/88888888/224/3221226335/371885042.smil/index.m3u8?fmt=ts2hls'), ('湖南卫视4K', '卫视', 'upgrade', '湖南卫视', 'http://10.255.128.136/PLTV/88888888/224/3221226340/372319159.smil/index.m3u8?fmt=ts2hls'), ('江苏卫视4K', '卫视', 'upgrade', '江苏卫视', 'http://10.255.128.136/PLTV/88888888/224/3221226305/372319109.smil/index.m3u8?fmt=ts2hls'), ('东方卫视4K', '卫视', 'upgrade', '东方卫视', 'http://10.255.128.136/PLTV/88888888/224/3221226309/372319186.smil/index.m3u8?fmt=ts2hls'), ('浙江卫视4K', '卫视', 'upgrade', '浙江卫视', 'http://10.255.128.136/PLTV/88888888/224/3221226336/372319077.smil/index.m3u8?fmt=ts2hls'), ('山东卫视4K', '卫视', 'upgrade', '山东卫视', 'http://10.255.128.136/PLTV/88888888/224/3221226332/372318986.smil/index.m3u8?fmt=ts2hls'), ('丹东生活', '辽宁地方', 'new', '丹东新闻综合', 'http://10.255.128.136/PLTV/88888888/224/3221225839/10000100000000060000000000411751_0.smil/index.m3u8?fmt=ts2hls'), ('营口公共', '辽宁地方', 'new', '营口新闻综合', 'http://10.255.128.136/PLTV/88888888/224/3221225855/10000100000000060000000000500392_0.smil/index.m3u8?fmt=ts2hls'), ('阜新教育', '辽宁地方', 'new', '阜新综合', 'http://10.255.128.136/PLTV/88888888/224/3221226308/10000100000000060000000001081209_0.smil/index.m3u8?fmt=ts2hls'), ('辽宁(之声)综合广播', '辽宁地方', 'new', '@group-end', 'http://10.255.128.136/PLTV/88888888/224/3221226227/10000100000000060000000000713346_0.smil/index.m3u8?fmt=ts2hls'), ('辽宁交通广播', '辽宁地方', 'new', '@group-end', 'http://10.255.128.136/PLTV/88888888/224/3221226262/10000100000000060000000000801431_0.smil/index.m3u8?fmt=ts2hls'), ('睛彩竞技', '央视', 'new', '@cctv-tail', 'http://10.255.128.136/PLTV/88888888/224/3221226300/10000100000000060000000001081178_0.smil/index.m3u8?fmt=ts2hls?fmt=ts2hls'), ('睛彩青少', '央视', 'new', '@cctv-tail', 'http://10.255.128.136/PLTV/88888888/224/3221226319/10000100000000060000000001081183_0.smil/index.m3u8?fmt=ts2hls?fmt=ts2hls'), ('睛彩篮球', '央视', 'new', '@cctv-tail', 'http://10.255.128.136/PLTV/88888888/224/3221226285/10000100000000060000000001081181_0.smil/index.m3u8?fmt=ts2hls?fmt=ts2hls'), ('国学频道', '央视', 'new', '@cctv-tail', 'http://10.255.128.136/PLTV/88888888/224/3221226189/10000100000000060000000000635098_0.smil/index.m3u8?fmt=ts2hls'), ('证券服务', '央视', 'new', '@cctv-tail', 'http://10.255.128.136/PLTV/88888888/224/3221226242/10000100000000060000000000801337_0.smil/index.m3u8?fmt=ts2hls'), ('百姓健康', '央视', 'new', '@cctv-tail', 'http://10.255.128.136/PLTV/88888888/224/3221226283/10000100000000060000000000801403_0.smil/index.m3u8?fmt=ts2hls'), ('CETV4', '央视', 'new', '@cctv-end', 'http://10.255.128.136/PLTV/88888888/224/3221226256/10000100000000060000000000801381_0.smil/index.m3u8?fmt=ts2hls'), ('嘉佳卡通', '其他频道', 'new', '@after-contains:卡通', 'http://10.255.128.136/PLTV/88888888/224/3221225736/10000100000000060000000000000273_0.smil/index.m3u8?fmt=ts2hls'), ('聚鲨环球精选', '其他频道', 'new', '@after-contains:购物', 'http://10.255.128.136/PLTV/88888888/224/3221226250/10000100000000060000000000801407_0.smil/index.m3u8?fmt=ts2hls'), ('优购物', '其他频道', 'new', '@after-contains:购物', 'http://10.255.128.136/PLTV/88888888/224/3221226296/10000100000000060000000001081155_0.smil/index.m3u8?fmt=ts2hls')]
HW11_EXTRA = [('沈阳新闻综合', '辽宁地方', 'upgrade', '', 'http://10.255.128.136/PLTV/88888888/224/3221225786/10000100000000060000000000000323_0.smil/index.m3u8?fmt=ts2hls'), ('营口新闻综合', '辽宁地方', 'upgrade', '', 'http://10.255.128.136/PLTV/88888888/224/3221225856/10000100000000060000000000500390_0.smil/index.m3u8?fmt=ts2hls'), ('阜新综合', '辽宁地方', 'upgrade', '', 'http://10.255.128.136/PLTV/88888888/224/3221226312/10000100000000060000000001081218_0.smil/index.m3u8?fmt=ts2hls')]
HW11_BLOCK = """    # HD-BACKUP-PATCH-V11 inject Liaoning Telecom Huawei candidates after deduped.sort
    try:
        import re as _re11, urllib.parse as _up11
        _gkeys11 = ("group", "group_title", "group-title", "groupTitle", "group_name", "groupname", "category", "genre")
        _nkeys11 = ("name", "title", "tvg_name", "tvg-name", "channel_name", "channel")
        _ukeys11 = ("url", "address", "link", "stream")
        _alias11 = {"央视频道": "央视", "卫视频道": "卫视", "辽宁频道": "辽宁地方", "其他": "其他频道"}
        def _nm11(_x):
            for _k in _nkeys11 + ("tvg_id", "tvg-id"):
                _v = _x.get(_k)
                if isinstance(_v, str) and _v.strip():
                    return _v.strip().lstrip("\\u2618\\ufe0f\\U0001f4fa\\u2b50\\U0001f525\\u2728 ").strip()
            return ""
        def _grp11(_x):
            for _k in _gkeys11:
                _v = _x.get(_k)
                if isinstance(_v, str) and _v.strip():
                    _g = _v.strip().lstrip("\\u2618\\ufe0f\\U0001f4fa\\u2b50\\U0001f525\\u2728 ").strip()
                    return _alias11.get(_g, _g)
            return ""
        def _url11(_x):
            for _k in _ukeys11:
                if _x.get(_k):
                    return _x[_k]
            return ""
        def _norm11(_s):
            return _re11.sub(r"[\\s\\-_()（）]+", "", str(_s)).upper()
        # HW11-LOGO-20261217 台标映射（2026-12-17 实查 HEAD 200；
        # 营口公共/阜新教育/沈阳·营口新闻综合/阜新综合各库无图，用同类台兜底）
        _HW11_LOGOS = {'丹东生活': 'https://www.xn--rgv465a.top/tvlogo/丹东生活.png', '营口公共': 'https://www.xn--rgv465a.top/tvlogo/辽宁公共.png', '阜新教育': 'https://www.xn--rgv465a.top/tvlogo/辽宁教育青少.png', '辽宁(之声)综合广播': 'https://www.xn--rgv465a.top/tvlogo/辽宁之声.png', '辽宁交通广播': 'https://www.xn--rgv465a.top/tvlogo/辽宁交通广播.png', '睛彩竞技': 'https://www.xn--rgv465a.top/tvlogo/睛彩竞技.png', '睛彩青少': 'https://www.xn--rgv465a.top/tvlogo/睛彩青少.png', '睛彩篮球': 'https://www.xn--rgv465a.top/tvlogo/睛彩篮球.png', '国学频道': 'https://www.xn--rgv465a.top/tvlogo/国学频道.png', '证券服务': 'https://www.xn--rgv465a.top/tvlogo/证券服务.png', '百姓健康': 'https://www.xn--rgv465a.top/tvlogo/百姓健康.png', 'CETV4': 'https://www.xn--rgv465a.top/tvlogo/CETV4.png', '嘉佳卡通': 'https://www.xn--rgv465a.top/tvlogo/嘉佳卡通.png', '聚鲨环球精选': 'https://www.xn--rgv465a.top/tvlogo/聚鲨环球精选.png', '优购物': 'https://www.xn--rgv465a.top/tvlogo/优购物.png', 'CCTV-4K超高清': 'https://www.xn--rgv465a.top/tvlogo/CCTV4K.png', 'CCTV4K': 'https://www.xn--rgv465a.top/tvlogo/CCTV4K.png', 'CCTV16-4K奥林匹克频道': 'https://www.xn--rgv465a.top/tvlogo/CCTV-16.png', 'CCTV-16 4K奥林匹克': 'https://www.xn--rgv465a.top/tvlogo/CCTV-16.png', '欢笑剧场4K': 'https://www.xn--rgv465a.top/tvlogo/欢笑剧场.png', '4K欢笑剧场': 'https://www.xn--rgv465a.top/tvlogo/欢笑剧场.png', '丹东新闻综合': 'https://www.xn--rgv465a.top/tvlogo/丹东综合.png', '老故事': 'https://www.xn--rgv465a.top/tvlogo/老故事.png', 'CCTV老故事': 'https://www.xn--rgv465a.top/tvlogo/老故事.png', '沈阳新闻综合': 'https://tb.zbds.top/logo/沈阳新闻综合.png', '营口新闻综合': 'https://tb.zbds.top/logo/营口新闻综合.png', '阜新综合': 'https://www.xn--rgv465a.top/tvlogo/辽宁卫视.png', '辽宁卫视': 'https://www.xn--rgv465a.top/tvlogo/辽宁卫视.png', '四川卫视': 'https://www.xn--rgv465a.top/tvlogo/四川卫视.png', '四川卫视4K': 'https://www.xn--rgv465a.top/tvlogo/四川卫视.png', '北京卫视': 'https://www.xn--rgv465a.top/tvlogo/北京卫视.png', '北京卫视4K': 'https://www.xn--rgv465a.top/tvlogo/北京卫视.png', '广东卫视': 'https://www.xn--rgv465a.top/tvlogo/广东卫视.png', '广东卫视4K': 'https://www.xn--rgv465a.top/tvlogo/广东卫视.png', '深圳卫视': 'https://www.xn--rgv465a.top/tvlogo/深圳卫视.png', '深圳卫视4K': 'https://www.xn--rgv465a.top/tvlogo/深圳卫视.png', '湖南卫视': 'https://www.xn--rgv465a.top/tvlogo/湖南卫视.png', '湖南卫视4K': 'https://www.xn--rgv465a.top/tvlogo/湖南卫视.png', '江苏卫视': 'https://www.xn--rgv465a.top/tvlogo/江苏卫视.png', '江苏卫视4K': 'https://www.xn--rgv465a.top/tvlogo/江苏卫视.png', '东方卫视': 'https://www.xn--rgv465a.top/tvlogo/东方卫视.png', '东方卫视4K': 'https://www.xn--rgv465a.top/tvlogo/东方卫视.png', '浙江卫视': 'https://www.xn--rgv465a.top/tvlogo/浙江卫视.png', '浙江卫视4K': 'https://www.xn--rgv465a.top/tvlogo/浙江卫视.png', '山东卫视': 'https://www.xn--rgv465a.top/tvlogo/山东卫视.png', '山东卫视4K': 'https://www.xn--rgv465a.top/tvlogo/山东卫视.png', 'CCTV1': 'https://www.xn--rgv465a.top/tvlogo/CCTV-1.png', 'CCTV-1': 'https://www.xn--rgv465a.top/tvlogo/CCTV-1.png', 'CCTV-1综合': 'https://www.xn--rgv465a.top/tvlogo/CCTV-1.png', 'CCTV1综合': 'https://www.xn--rgv465a.top/tvlogo/CCTV-1.png', 'CCTV4K真4K': 'https://www.xn--rgv465a.top/tvlogo/CCTV4K.png', '辽宁公共': 'https://www.xn--rgv465a.top/tvlogo/辽宁公共.png', '辽宁都市': 'https://www.xn--rgv465a.top/tvlogo/辽宁都市.png', '辽宁影视剧': 'https://tb.zbds.top/logo/辽宁影视剧.png', '辽宁体育': 'https://tb.zbds.top/logo/辽宁体育.png', '辽宁生活': 'https://www.xn--rgv465a.top/tvlogo/辽宁生活.png', '辽宁经济': 'https://tb.zbds.top/logo/辽宁经济.png', '辽宁北方': 'https://www.xn--rgv465a.top/tvlogo/辽宁北方.png', '辽宁教育青少': 'https://tb.zbds.top/logo/辽宁教育青少.png', '蒙语卫视': 'https://www.xn--rgv465a.top/tvlogo/内蒙古蒙语卫视.png', '珠江卫视': 'https://gitee.com/suxuang/logo/raw/master/mylogo/广东珠江.png', '澳门卫视': 'https://gitee.com/suxuang/epglogo/raw/master/gangaotai/Aoshi1.png', '凤凰卫视': 'https://www.xn--rgv465a.top/tvlogo/凤凰卫视.png', '西藏卫视藏语': 'https://www.xn--rgv465a.top/tvlogo/西藏卫视.png', '陕西农林卫视': 'https://www.xn--rgv465a.top/tvlogo/陕西农林卫视.png', '上海卫视': 'https://www.xn--rgv465a.top/tvlogo/东方卫视.png', '辽河文化生活': 'https://www.xn--rgv465a.top/tvlogo/辽宁生活.png', '锦州': 'https://tb.zbds.top/logo/锦州.png', '大连新闻综合': 'https://tb.zbds.top/logo/大连新闻综合.png', '朝阳融媒': 'https://www.xn--rgv465a.top/tvlogo/朝阳融媒.png', '辽宁宜佳购物': 'https://www.xn--rgv465a.top/tvlogo/辽宁宜佳购物.png', '本溪综合': 'https://tb.zbds.top/logo/辽宁卫视.png', '辽阳新闻综合': 'https://tb.zbds.top/logo/辽宁卫视.png', '鞍山新闻综合': 'https://tb.zbds.top/logo/辽宁卫视.png', '抚顺综合': 'https://tb.zbds.top/logo/辽宁卫视.png', '锦州新闻综合': 'https://tb.zbds.top/logo/辽宁卫视.png', '盘锦新闻综合': 'https://tb.zbds.top/logo/辽宁卫视.png', '铁岭新闻综合': 'https://tb.zbds.top/logo/辽宁卫视.png', '葫芦岛新闻综合': 'https://tb.zbds.top/logo/辽宁卫视.png', '朝阳新闻综合': 'https://tb.zbds.top/logo/辽宁卫视.png', 'CCTV-卫生健康': 'https://www.xn--rgv465a.top/tvlogo/卫生健康.png', '卫生健康': 'https://www.xn--rgv465a.top/tvlogo/卫生健康.png', 'CCTV-发现之旅': 'https://www.xn--rgv465a.top/tvlogo/发现之旅.png', '发现之旅': 'https://www.xn--rgv465a.top/tvlogo/发现之旅.png', '央视文化精品': 'https://www.xn--rgv465a.top/tvlogo/文化精品.png', '文化精品': 'https://www.xn--rgv465a.top/tvlogo/文化精品.png', 'CCTV中学生': 'https://www.xn--rgv465a.top/tvlogo/中学生.png', '中学生': 'https://www.xn--rgv465a.top/tvlogo/中学生.png', 'CCTV-证券服务': 'https://www.xn--rgv465a.top/tvlogo/证券服务.png', 'CCTV-百姓健康': 'https://www.xn--rgv465a.top/tvlogo/百姓健康.png'}
        # HW11-LOGOSYNC-20261217 台标字段全集：同台两份条目字段集可能不同
        # （一份只有 tvg-logo、一份有 logo/logo_url），只写已存在字段会漏掉
        # 输出实际读的那个字段（真机辽宁地方辽宁卫视无台标根因），故全字段写
        _lkeys11 = ("tvg_logo", "tvg-logo", "logo", "icon", "tvg_icon",
                    "logo_url", "logoUrl", "image", "img", "pic", "picture",
                    "thumbnail", "cover", "icon_url")
        def _logo11(_x):
            return next((_x.get(_k) for _k in _lkeys11
                         if isinstance(_x.get(_k), str) and _x[_k].strip()), "")
        def _set_logo11(_x, _logo, _force=False):
            if not _logo or (_logo11(_x) and not _force):
                return
            for _k in _lkeys11:
                _x[_k] = _logo
        # HW11-ALIVEFIX-20261217 台标派生（2026-12-17 HEAD 实查 200）：
        # CCTV数字台（含 CCTV-1综合等带后缀名）→ fanmingming CCTV数字.png；
        # 卫视台名 → fanmingming 台名.png（实查 404 的上海/蒙语/珠江/澳门/
        # 凤凰/西藏藏语/陕西农林/福建海峡/凤凰台走映射表或保留原图不派生）
        _logo_no_derive11 = {"上海卫视", "蒙语卫视", "珠江卫视", "澳门卫视",
                             "凤凰卫视", "凤凰卫视台", "西藏卫视藏语",
                             "陕西农林卫视", "福建海峡卫视"}
        def _derive_logo11(_x):
            _n = _nm11(_x)
            _lg = _HW11_LOGOS.get(_n) or _HW11_LOGOS.get(_canon11(_n))
            if _lg:
                return _lg
            _m = _re11.match(r"(?i)CCTV-?(\\d+\\+?)(综合|财经|综艺|国际|体育|电影|军事|国防军事|电视剧|纪录|科教|戏曲|社会与法|新闻|少儿|音乐|奥林匹克|农业农村)?$", _n)
            if _m:
                return "https://www.xn--rgv465a.top/tvlogo/CCTV-" + _m.group(1) + ".png"
            if _re11.match(r"(?i)CCTV-?5\\+(体育赛事)?$", _n):
                return "https://www.xn--rgv465a.top/tvlogo/CCTV-5+.png"
            if _grp11(_x) == "央视":
                _dig = _re11.sub(r"^央视", "", _re11.sub(r"(?i)^CCTV-?", "", _n))
                if _dig in ("风云足球", "风云音乐", "风云剧场", "第一剧场",
                            "怀旧剧场", "兵器科技", "女性时尚", "世界地理",
                            "卫生健康", "发现之旅", "电视指南", "高尔夫网球",
                            "文化精品", "央视台球", "书画", "收藏天下",
                            "中学生", "4欧洲", "4美洲") or _n.upper().startswith("CGTN"):
                    _fn = "CGTN" if _n.upper().startswith("CGTN") else \
                        ("CCTV" + _dig if _dig in ("4欧洲", "4美洲") else _dig)
                    return "https://www.xn--rgv465a.top/tvlogo/" + _up11.quote(_fn) + ".png"
            # HW11-CCTV16FIX-20261217 未知央视台通用图兜底（CCTV.png 实查
            # 404，用实查 200 的 CCTV-1.png），全线审计不许空白
            if _grp11(_x) == "央视" and (_n.upper().startswith("CCTV")
                                          or _n.startswith("央视")):
                return "https://www.xn--rgv465a.top/tvlogo/CCTV-1.png"
            _sat = {"上海东方卫视": "东方卫视"}.get(_n, _n)
            if _grp11(_x) == "卫视" and _sat.endswith("卫视") \
                    and _sat not in _logo_no_derive11:
                return "https://www.xn--rgv465a.top/tvlogo/" + _up11.quote(_sat) + ".png"
            return ""
        def _fix_logos11():
            for _x in deduped:
                _lg = _derive_logo11(_x)
                if _lg:
                    # 辽宁卫视/CCTV1 强制覆盖：残留坏图/空字段不许赢过映射图
                    _force = (_grp11(_x) == "央视"
                              or _canon11(_nm11(_x)) in ("辽宁卫视", "CCTV1"))
                    _set_logo11(_x, _lg, _force=_force)
        # HW11-LOGOSYNC-20261217 同台台标同步：按归一台名（异名归一）分组，
        # 任一线/任一份有台标则全台所有条目强制补同一张；辽宁卫视优先用
        # 卫视组那张；全台都无台标时用 _HW11_LOGOS 映射（实查 200）兜底。
        # 返回 (同步条目数, v11 动过的台中仍无台标名单)
        _logo_canon11 = {"上海东方卫视": "东方卫视", "东方卫视4K": "东方卫视",
                         "CCTV4K真4K": "CCTV4K", "CCTV-4K真4K": "CCTV4K",
                         "CCTV-4K超高清": "CCTV4K", "CCTV-4K": "CCTV4K",
                         "CCTV16-4K奥林匹克频道": "CCTV-16 4K奥林匹克",
                         "欢笑剧场4K": "4K欢笑剧场", "老故事": "CCTV老故事",
                         "国学": "国学频道", "辽宁之声": "辽宁(之声)综合广播",
                         "辽宁综合广播": "辽宁(之声)综合广播"}
        def _canon11(_n):
            _n = _re11.sub(r"[（(【].*?[）)】]", "", str(_n)).strip()
            if _n in _logo_canon11:
                return _logo_canon11[_n]
            if _re11.match(r"(?i)CCTV-?4K(真4K|超高清)?$", _n):
                return "CCTV4K"
            _m = _re11.match(r"(?i)CCTV-?(\\d+\\+?)(综合|财经|综艺|国际|体育|电影|军事|国防军事|电视剧|纪录|科教|戏曲|社会与法|新闻|少儿|音乐|奥林匹克|农业农村|体育赛事)?$", _n)
            if _m and _m.group(2) not in ("欧洲", "美洲"):
                return "CCTV" + _m.group(1)
            _n = _re11.sub(r"(?i)(4K|8K|高清|标清|FHD|HD)+$", "", _n).strip()
            return _logo_canon11.get(_n, _n)
        def _sync_logos11():
            _by11 = {}
            for _x in deduped:
                _by11.setdefault(_norm11(_canon11(_nm11(_x))), []).append(_x)
            _synced11 = 0
            for _ents in _by11.values():
                _names = {_canon11(_nm11(_x)) for _x in _ents}
                _pick = ""
                if "辽宁卫视" in _names:
                    _pick = next((_logo11(_x) for _x in _ents
                                  if _grp11(_x) == "卫视" and _logo11(_x)), "")
                if not _pick:
                    _freq = {}
                    for _x in _ents:
                        if _logo11(_x):
                            _freq[_logo11(_x)] = _freq.get(_logo11(_x), 0) + 1
                    if _freq:
                        _pick = max(_freq, key=lambda _k: _freq[_k])
                if _names & {"辽宁卫视", "CCTV1"} or any(
                        _grp11(_x) == "央视" for _x in _ents):
                    _pick = next((_derive_logo11(_x) for _x in _ents
                                  if _derive_logo11(_x)), _pick)
                if not _pick:
                    _pick = next((_derive_logo11(_x) for _x in _ents
                                  if _derive_logo11(_x)), "")
                if _pick:
                    for _x in _ents:
                        if _logo11(_x) != _pick or any(
                                _x.get(_k) != _pick for _k in _lkeys11):
                            _set_logo11(_x, _pick, _force=True)
                            _synced11 += 1
            _touched11 = []
            for (_n, _g, _k, _a, _u) in _HW11_ITEMS:
                for _t in (_n, _a):
                    if _t and not _t.startswith("@") \
                            and _canon11(_t) not in _touched11:
                        _touched11.append(_canon11(_t))
            _touched11.append("辽宁卫视")
            _miss_logo11 = []
            for _t in _touched11:
                _ents = _by11.get(_norm11(_t), [])
                _logos = {_logo11(_x) for _x in _ents}
                if not _ents or _logos == {""} or len(_logos) != 1:
                    _miss_logo11.append(_t)
            # HW11-ALIVEFIX-20261217 全线台标审计：央视/卫视/辽宁地方每台
            # winner（组内该台首条非 backup）tvg-logo 必须非空
            # 全线审计：三组每条（含 backup）台标非空且全字段一致，
            # 播放器取第一条线/任一字段都不能空白（真机 winner 有图仍空白）
            _win_miss11 = []
            for _x in deduped:
                _g = _grp11(_x)
                if _g not in ("央视", "卫视", "辽宁地方"):
                    continue
                _lg = _logo11(_x)
                if not _lg or any(_x.get(_k) != _lg for _k in _lkeys11):
                    _win_miss11.append(_g + "/" + _nm11(_x))
            return _synced11, _miss_logo11, _win_miss11
        # HW11-GRPORDER-20261217 捕获 v11 动手前的分组首现序（原定版分组序），
        # 块尾按此序 regroup，绝不改变任何分组的相对首现序
        _grp_order11 = []
        for _x in deduped:
            _g = _grp11(_x)
            if _g not in _grp_order11:
                _grp_order11.append(_g)
        # 移除死台辽宁移动电视同一地址的现表条目
        deduped[:] = [_x for _x in deduped if _url11(_x) != _HW11_DEAD]
        # HW11-FINAL-20261217 中兴平台地址彻底删除（用户家华为光猫，
        # 中兴线永远用不了，不留备用）：全表排查 10.255.129.26 / ZTE_EPG16，
        # 独立辽宁卫视4K 台一并移除；辽宁卫视电信高清第一、原备用其后
        def _is11(_x, _target):
            return any(isinstance(_x.get(_k), str) and _norm11(_x[_k].strip().lstrip("\u2618\ufe0f\U0001f4fa\u2b50\U0001f525\u2728 ").strip()) == _norm11(_target)
                       for _k in _nkeys11)
        # HW11-NOCROSS-20261217 新增台地址集合（克隆/合并时绝不挂到别的台名下）
        _new_urls11 = {_u for (_n, _g, _k, _a, _u) in _HW11_ITEMS if _k == "new"}
        def _is_zte11(_x):
            _u = str(_url11(_x))
            return "10.255.129.26" in _u or "ZTE_EPG" in _u.upper()
        _zte_removed11 = sum(1 for _x in deduped if _is_zte11(_x) or _is11(_x, "辽宁卫视4K"))
        deduped[:] = [_x for _x in deduped if not _is_zte11(_x) and not _is11(_x, "辽宁卫视4K")]
        # HW11-ALIVEFIX-20261217 删 CCTV8K（用户实测无法播放）与 1905电影网：
        # 全表按台名异名删除，不留注入/备用
        def _is_cctv8k11(_x):
            return any(isinstance(_x.get(_k), str) and _re11.match(
                r"(?i)CCTV-?8K(\\s*HD)?(\\s*\\(1080p\\))?$",
                _x[_k].strip().lstrip("\u2618\ufe0f\U0001f4fa\u2b50\U0001f525\u2728 ").strip())
                for _k in _nkeys11 + ("tvg_id", "tvg-id"))
        def _is_1905_11(_x):
            return any(isinstance(_x.get(_k), str) and _re11.match(
                r"1905(电影网|电影|频道)?$",
                _x[_k].strip().lstrip("\u2618\ufe0f\U0001f4fa\u2b50\U0001f525\u2728 ").strip())
                for _k in _nkeys11 + ("tvg_id", "tvg-id"))
        _cctv8k_removed11 = sum(1 for _x in deduped if _is_cctv8k11(_x))
        _m1905_removed11 = sum(1 for _x in deduped if _is_1905_11(_x))
        deduped[:] = [_x for _x in deduped
                      if not _is_cctv8k11(_x) and not _is_1905_11(_x)]
        def _ln_first11(_grpname):
            _slots = [_i for _i, _x in enumerate(deduped)
                      if _is11(_x, "辽宁卫视") and _grp11(_x) == _grpname
                      and _url11(_x) not in _new_urls11]
            if len(_slots) > 1:
                _ents = [deduped[_i] for _i in _slots]
                _ents.sort(key=lambda _x: 0 if "10.255.128.136" in str(_url11(_x)) else 1)
                for _i, _x in zip(_slots, _ents):
                    deduped[_i] = _x
                if _ents:
                    _ents[0]["_backup"] = False
                    for _x in _ents[1:]:
                        _x["_backup"] = True
        _ln_first11("辽宁地方")
        def _anchor_idx11(_anchor, _grp, _same):
            if _anchor == "@cctv-head":
                _gi = [_i for _i, _x in enumerate(deduped) if _grp11(_x) == "央视"]
                return _gi[0] if _gi else len(deduped)
            if _anchor in ("@group-end", "@cctv-end"):
                _gi = [_i for _i, _x in enumerate(deduped) if _grp11(_x) == _grp]
                return (_gi[-1] + 1) if _gi else len(deduped)
            if _anchor == "@cctv-tail":
                _cg = [_i for _i, _x in enumerate(deduped)
                       if _grp11(_x) == "央视" and _nm11(_x).upper().startswith("CGTN")]
                if _cg:
                    return _cg[0]
                _gi = [_i for _i, _x in enumerate(deduped) if _grp11(_x) == "央视"]
                return (_gi[-1] + 1) if _gi else len(deduped)
            if _anchor.startswith("@after-contains:"):
                _kw = _anchor.split(":", 1)[1]
                _ci = [_i for _i, _x in enumerate(deduped)
                       if _grp11(_x) == _grp and _kw in _nm11(_x)]
                if _ci:
                    return _ci[-1] + 1
                _gi = [_i for _i, _x in enumerate(deduped) if _grp11(_x) == _grp]
                return (_gi[-1] + 1) if _gi else len(deduped)
            if _same:
                return deduped.index(_same[-1]) + 1
            _gi = [_i for _i, _x in enumerate(deduped) if _grp11(_x) == _grp]
            return (_gi[-1] + 1) if _gi else len(deduped)
        for _name, _grp, _kind, _anchor, _url in _HW11_ITEMS:
            _exist11 = [_x for _x in deduped if _url11(_x) == _url]
            if _exist11 and _kind != "new":
                _lg11 = _HW11_LOGOS.get(_name) or _HW11_LOGOS.get(_anchor)
                for _x in _exist11:
                    _set_logo11(_x, _lg11)
                continue
            # 台名别名（盒子实际台名异名：上海东方卫视=东方卫视等），
            # 4K/升级线按别名找同台并入其第一线，不因台名不一致单独成台
            _aliases11 = {
                "东方卫视": ["东方卫视", "上海东方卫视", "东方卫视4K"],
                "北京卫视": ["北京卫视", "北京卫视4K"],
                "广东卫视": ["广东卫视", "广东卫视4K"],
                "深圳卫视": ["深圳卫视", "深圳卫视4K"],
                "湖南卫视": ["湖南卫视", "湖南卫视4K"],
                "江苏卫视": ["江苏卫视", "江苏卫视4K"],
                "浙江卫视": ["浙江卫视", "浙江卫视4K"],
                "山东卫视": ["山东卫视", "山东卫视4K"],
                "四川卫视": ["四川卫视", "四川卫视4K"],
                "CCTV4K": ["CCTV4K", "CCTV4K真4K", "CCTV-4K真4K", "CCTV-4K超高清", "CCTV-4K"],
                "CCTV-16 4K奥林匹克": ["CCTV-16 4K奥林匹克", "CCTV16-4K奥林匹克频道", "CCTV-16奥林匹克"],
                "4K欢笑剧场": ["4K欢笑剧场", "欢笑剧场4K", "欢笑剧场"],
                "CCTV老故事": ["CCTV老故事", "老故事"],
                "国学频道": ["国学频道", "国学"],
                "优购物": ["优购物", "优购物频道"],
                "嘉佳卡通": ["嘉佳卡通", "嘉佳卡通频道"],
                "辽宁(之声)综合广播": ["辽宁(之声)综合广播", "辽宁之声", "辽宁综合广播"],
                "辽宁交通广播": ["辽宁交通广播", "辽宁交通广播电台"],
            }
            def _match11(_x, _target):
                _cands = _aliases11.get(_target, [_target])
                _n = _norm11(_nm11(_x))
                _n2 = _norm11(_re11.sub(r"(?i)(4K|8K|高清|标清|FHD|HD)+$", "",
                                        _re11.sub(r"[（(【].*?[）)】]", "", _nm11(_x)).strip()))
                return _n in [_norm11(_c) for _c in _cands] or _n2 == _norm11(_target)
            _same = [_x for _x in deduped if _match11(_x, _anchor or _name)]
            if _kind == "new":
                # HW11-ALIVEFIX-20261217 新增台接管：盒子已有同名/异名条目
                # 或同地址挂别名时旧逻辑跳过注入致 7 台缺失；改为接管首条
                # 改名归一+换电信地址+移锚点位，其余同台条目改名作备用
                _cand11 = [_x for _x in deduped
                           if _match11(_x, _name) or _url11(_x) == _url]
                if _cand11:
                    _e = _cand11[0]
                    deduped.remove(_e)
                    for _o in _cand11[1:]:
                        if _url11(_o) == _url:
                            deduped.remove(_o)
                        else:
                            for _k in _nkeys11 + ("tvg_id", "tvg-id", "tvgId",
                                                  "tvgName", "channel_id",
                                                  "channelId", "epg_id", "epgId"):
                                if _k in _o:
                                    _o[_k] = _name
                            _o["name"] = _name
                            _o["tvg_id"] = _name
                            _o["_backup"] = True
                    for _k, _v in list(_e.items()):
                        _kl = _k.lower()
                        if "id" in _kl or _kl in ("kid", "key", "_key", "uuid", "guid"):
                            _e[_k] = _name
                    _e.pop("_winner_url", None)
                    for _k in _nkeys11 + ("tvg_id", "tvg-id", "tvgId", "tvgName",
                                          "channel_id", "channelId",
                                          "epg_id", "epgId"):
                        if _k in _e:
                            _e[_k] = _name
                    _e["name"] = _name
                    _e["tvg_id"] = _name
                    _gtmpl11 = next((_x for _x in deduped if _grp11(_x) == _grp), None)
                    _gval11 = next((_gtmpl11[_k] for _k in _gkeys11
                                    if _gtmpl11 is not None
                                    and isinstance(_gtmpl11.get(_k), str)
                                    and _gtmpl11[_k].strip()), _grp)
                    for _k in _gkeys11:
                        if _k in _e:
                            _e[_k] = _gval11
                    if not any(_k in _e for _k in _gkeys11):
                        _e["group"] = _gval11
                    for _k in _ukeys11:
                        if _k in _e:
                            _e[_k] = _url
                    if not any(_k in _e for _k in _ukeys11):
                        _e["url"] = _url
                    if "PLTV" in _url:
                        _e["catchup"] = "default"
                        _cs = _url + "&playseek={(b)yyyyMMddHHmmss}-{(e)yyyyMMddHHmmss}"
                        _e["catchup_source"] = _cs
                        if "catchup-source" in _e:
                            _e["catchup-source"] = _cs
                    _e["_backup"] = False
                    if "_telecom" in _e:
                        _e["_telecom"] = True
                    _set_logo11(_e, _HW11_LOGOS.get(_name), _force=True)
                    _idx = _anchor_idx11(_anchor, _grp, _same)
                    _ref = deduped[min(_idx, len(deduped) - 1)] if deduped else {}
                    _e["_pos"] = _ref.get("_pos", 0) - 0.0005
                    deduped.insert(_idx, _e)
                    continue
            if _kind == "upgrade" and _same and "PLTV" in _url11(_same[0]) and not _name.endswith("4K"):
                continue  # 第一线已是电信线，不重复加
            _tmpl = None
            if _kind == "upgrade" and _same:
                _tmpl = _same[0]
            else:
                # HW11-FINAL-20261217 新增/缺失升级台克隆组内首条模板（真机证明
                # 能存活到输出）；克隆锚点台会带入其数字 id/拼音 _key 等非台名
                # 身份字段，下游按身份去重合并把新增台吞掉（丹东生活等消失）
                _tmpl = next((_x for _x in deduped if _grp11(_x) == _grp), None) or (_same[0] if _same else None)
            if _tmpl is None:
                continue
            _e = dict(_tmpl)
            if _kind == "new" or (_kind == "upgrade" and not _same):
                # 升级台在 deduped 缺失时同样 scrub 身份，绝不挂组首条台名
                _idname11 = _name if _kind == "new" else (_anchor or _name)
                # HW11-NOCROSS-20261217 身份全字段 scrub：模板所有等于其台名/
                # tvg-id 的字符串字段（tvgId/channel_id/epg_id 等未知键一并）
                # 全部换成新台名，播放器按任一身份字段合并都不会串台
                _ident11 = {_nm11(_tmpl)}
                for _k in ("tvg_id", "tvg-id", "tvgId", "channel_id", "epg_id", "id"):
                    if isinstance(_tmpl.get(_k), str) and _tmpl[_k].strip():
                        _ident11.add(_tmpl[_k].strip())
                _skip11 = set(_gkeys11) | set(_ukeys11) | set(_lkeys11) | {
                    "catchup", "catchup_source", "catchup-source", "catchupSource",
                    "_pos", "_backup", "_telecom", "_winner_url", "matched"}
                for _k, _v in list(_e.items()):
                    if _k not in _skip11 and isinstance(_v, str) and _v.strip() in _ident11:
                        _e[_k] = _idname11
                # HW11-FINAL-20261217 身份 scrub 加强：含模板台名/tvg-id 子串的
                # 字符串字段替换子串；id 类键（数字 id、拼音 _key/kid、异名
                # epg_id 等非台名值）无条件设本台名；删 _winner_url 防被当
                # 锚点台备用线合并。下游按任一身份字段去重都不会吞新增台
                for _k, _v in list(_e.items()):
                    if _k in _skip11:
                        continue
                    _kl = _k.lower()
                    if "id" in _kl or _kl in ("kid", "key", "_key", "uuid", "guid"):
                        _e[_k] = _idname11
                    elif isinstance(_v, str):
                        for _iv in sorted(_ident11, key=len, reverse=True):
                            if len(_iv) >= 2 and _iv in _v and _v != _idname11:
                                _e[_k] = _v.replace(_iv, _idname11)
                                _v = _e[_k]
                _e.pop("_winner_url", None)
                for _k in _nkeys11 + ("tvg_id", "tvg-id", "tvgId", "tvgName",
                                      "channel_id", "channelId", "epg_id", "epgId"):
                    if _k in _e:
                        _e[_k] = _idname11
                _e["name"] = _idname11
                _e["tvg_id"] = _idname11
                _logo = _HW11_LOGOS.get(_name) or (
                    "https://www.xn--rgv465a.top/tvlogo/" + _up11.quote(
                        _re11.sub(r"4K$", "", _name)) + ".png")
                _set_logo11(_e, _logo, _force=True)
            for _k in _ukeys11:
                if _k in _e:
                    _e[_k] = _url
            if not any(_k in _e for _k in _ukeys11):
                _e["url"] = _url
            if _kind == "upgrade":
                _lg11 = _HW11_LOGOS.get(_name) or _HW11_LOGOS.get(_anchor)
                _set_logo11(_e, _lg11)
                for _x in _same:
                    _set_logo11(_x, _lg11)
            if "PLTV" in _url:
                _e["catchup"] = "default"
                _cs = _url + "&playseek={(b)yyyyMMddHHmmss}-{(e)yyyyMMddHHmmss}"
                _e["catchup_source"] = _cs
                if "catchup-source" in _e:
                    _e["catchup-source"] = _cs
            else:
                # 非 PLTV 线不造回看参数，删模板残留
                for _ck in ("catchup", "catchup_source", "catchup-source", "catchupSource"):
                    _e.pop(_ck, None)
            _e["_backup"] = False
            if "_telecom" in _e:
                _e["_telecom"] = True
            if _kind == "upgrade" and _same:
                _idx = deduped.index(_same[0])
                for _x in _same:
                    _x["_backup"] = True
                _e["_pos"] = _same[0].get("_pos", 0) - 0.001
                deduped.insert(_idx, _e)
                continue
            _idx = _anchor_idx11(_anchor, _grp, _same)
            _ref = deduped[min(_idx, len(deduped) - 1)] if deduped else {}
            _e["_pos"] = _ref.get("_pos", 0) - 0.0005
            deduped.insert(_idx, _e)
        # 卫视组增加辽宁卫视（2026-12-17 09:35 用户要求）：克隆辽宁地方组
        # 辽宁卫视全部线路（电信高清第一、旧线备用，回看参数照搬，中兴线已删），
        # 只改分组为卫视组，地方组第一的辽宁卫视保留不动，两处都有；
        # 幂等靠卫视组内已有辽宁卫视条目判断，不因地址已存在而跳过。
        _ln_local11 = [_x for _x in deduped if _is11(_x, "辽宁卫视") and _grp11(_x) == "辽宁地方"
                       and _url11(_x) not in _new_urls11]
        _ln_sat11 = [_x for _x in deduped if _is11(_x, "辽宁卫视") and _grp11(_x) == "卫视"]
        if _ln_local11 and not _ln_sat11:
            _sat_tmpl11 = next((_x for _x in deduped if _grp11(_x) == "卫视"), None)
            if _sat_tmpl11 is not None:
                _gval11 = next((_sat_tmpl11[_k] for _k in _gkeys11
                                if isinstance(_sat_tmpl11.get(_k), str) and _sat_tmpl11[_k].strip()),
                               "卫视频道")
                _clones11 = []
                for _x in _ln_local11:
                    _e = dict(_x)
                    for _k in _gkeys11:
                        if _k in _e:
                            _e[_k] = _gval11
                    if not any(_k in _e for _k in _gkeys11):
                        _e["group"] = _gval11
                    _clones11.append(_e)
                _sat_idx11 = [_i for _i, _x in enumerate(deduped) if _grp11(_x) == "卫视"]
                _ins11 = (_sat_idx11[-1] + 1) if _sat_idx11 else len(deduped)
                deduped[_ins11:_ins11] = _clones11
        _ln_first11("卫视")
        _fix_logos11()
        # 卫视组按行政级别稳定重排（只动卫视组内部槽位，其他组顺序不动；
        # 同台多线整组移动、线序不变，未知新台保持相对顺序排组末尾；幂等）
        _sat_order11 = [
            # 第一档 直辖市（上海卫视同城紧跟东方卫视后）
            "北京卫视", "天津卫视", "东方卫视", "上海卫视", "重庆卫视",
            # 第二档 省/自治区卫视按区划代码序（东南=福建；西藏藏语、兵团紧跟本省区后）
            "河北卫视", "山西卫视", "内蒙古卫视", "辽宁卫视", "吉林卫视", "黑龙江卫视",
            "江苏卫视", "浙江卫视", "安徽卫视", "东南卫视", "江西卫视", "山东卫视",
            "河南卫视", "湖北卫视", "湖南卫视", "广东卫视", "广西卫视", "海南卫视",
            "四川卫视", "贵州卫视", "云南卫视", "西藏卫视", "西藏卫视藏语", "陕西卫视",
            "甘肃卫视", "青海卫视", "宁夏卫视", "新疆卫视", "兵团卫视",
            # 第三档 计划单列市+省级专业/其他合并档，按所属省区划序
            # （广东同省内省级专业台南方/珠江/大湾区在前、计划单列市深圳在后；
            #   大连/宁波/青岛若有按所属省区划序插入同档）
            "蒙语卫视", "大连卫视", "延边卫视", "宁波卫视", "山东教育卫视", "青岛卫视",
            "厦门卫视", "南方卫视", "珠江卫视", "大湾区卫视", "深圳卫视",
            "三沙卫视", "康巴卫视", "陕西农林卫视", "农林卫视", "安多卫视",
            # 第四档 港澳台及境外华语（2026-12-17 09:39 用户要求与合并档交换位置）
            "香港卫视", "凤凰卫视", "凤凰卫视台", "澳门卫视", "澳亚卫视", "莲花卫视",
            "海峡卫视", "福建海峡卫视", "人间卫视", "星空卫视",
        ]
        _sat_rank11 = {_norm11(_n): _i for _i, _n in enumerate(_sat_order11)}
        _sat_alias11 = {"福建卫视": "东南卫视", "西藏藏语卫视": "西藏卫视藏语",
                        "山东教育": "山东教育卫视", "香港台": "香港卫视",
                        "澳门台": "澳门卫视", "凤凰台": "凤凰卫视台", "上视": "上海卫视"}
        for _a, _b in _sat_alias11.items():
            _sat_rank11[_norm11(_a)] = _sat_rank11[_norm11(_b)]
        def _sat_key11(_x):
            for _k in _nkeys11 + ("tvg_id", "tvg-id"):
                _v = _x.get(_k)
                if isinstance(_v, str) and _v.strip():
                    _n = _v.strip().lstrip("\\u2618\\ufe0f\\U0001f4fa\\u2b50\\U0001f525\\u2728 ").strip()
                    _n = _re11.sub(r"[（(【].*?[）)】]", "", _n).strip()
                    _n = _re11.sub(r"(?i)(4K|8K|高清|标清|FHD|HD|频道)+$", "", _n).strip()
                    _n = {"上海东方卫视": "东方卫视", "东方卫视4K": "东方卫视"}.get(_n, _n)
                    if _norm11(_n) in _sat_rank11:
                        return _sat_rank11[_norm11(_n)]
            return len(_sat_order11)
        _slots11 = [_i for _i, _x in enumerate(deduped) if _grp11(_x) == "卫视"]
        if _slots11:
            _ents11 = [deduped[_i] for _i in _slots11]
            _first11 = {}
            for _j, _x in enumerate(_ents11):
                _first11.setdefault(_norm11(_nm11(_x)), _j)
            _ord11 = sorted(range(len(_ents11)),
                            key=lambda _j: (_sat_key11(_ents11[_j]), _j))
            for _i, _j in zip(_slots11, _ord11):
                deduped[_i] = _ents11[_j]
            _sat11 = [deduped[_i] for _i in _slots11]
            if all(isinstance(_x.get("_pos"), (int, float)) for _x in _sat11):
                for _x, _p in zip(_sat11, sorted(_x["_pos"] for _x in _sat11)):
                    _x["_pos"] = _p
        # HW11-NOCROSS-20261217 终检：新增台地址绝不挂在别的台名下，
        # 新增台条目身份字段强制等于本台名
        _new_name_by_url11 = {_u: _n for (_n, _g, _k, _a, _u) in _HW11_ITEMS if _k == "new"}
        for _x in deduped:
            _nn11 = _new_name_by_url11.get(_url11(_x))
            if _nn11:
                for _k in _nkeys11 + ("tvg_id", "tvg-id", "tvgId", "tvgName",
                                      "channel_id", "channelId", "epg_id", "epgId"):
                    if _k in _x:
                        _x[_k] = _nn11
                _x["name"] = _nn11
                _x["tvg_id"] = _nn11
        # 央视组内序重排（2026-12-17 10:47 用户定版：CCTV4K真4K 第一位、
        # CCTV-1 第二（CCTV8K 已删）；CCTV-16 4K奥林匹克在 CCTV-15 后
        # 15→16 4K→16→17；央视台球紧跟风云足球；CCTV-4欧洲/美洲紧跟国际）
        # HW11-CCTV16FIX-20261217 rank 稳健化：剥 CCTV 前任意前缀，
        # 只有带 4K 的 16 给 17.5，普通 CCTV-16奥林匹克给 18
        def _cctv_rank11(_x):
            _best = 40
            for _k in _nkeys11 + ("tvg_id", "tvg-id", "tvgId"):
                _v = _x.get(_k)
                if not (isinstance(_v, str) and _v.strip()):
                    continue
                _n = _re11.sub(r"[\s\-_]+", "", _v.strip())
                _n = _re11.sub(r"(高清|标清|HD|hd)$", "", _n)
                if "CCTV" in _n.upper():
                    _n = _n[_n.upper().index("CCTV"):]
                _named = {"风云足球": 22, "风云音乐": 23, "风云剧场": 24,
                          "第一剧场": 25, "怀旧剧场": 26, "兵器科技": 27,
                          "女性时尚": 28, "世界地理": 29, "卫生健康": 30,
                          "发现之旅": 31, "电视指南": 32, "高尔夫网球": 33,
                          "文化精品": 34, "央视台球": 22.5, "台球": 22.5, "书画": 36,
                          "收藏天下": 37, "中学生": 38, "老故事": 39,
                          "睛彩竞技": 39.1, "睛彩青少": 39.2, "睛彩篮球": 39.3,
                          "国学频道": 39.4, "证券服务": 39.5, "百姓健康": 39.6}
                if _n.upper().startswith("CCTV16") and "4K" in _n.upper():
                    _r = 17.5
                elif _n.upper().startswith("CCTV16"):
                    _r = 18
                elif _re11.match(r"(?i)CCTV(4K|8K)(真4K|真8K|超高清)?$", _n):
                    _r = -2 if "4K" in _n.upper() else -1
                else:
                    _m = _re11.match(r"(?i)CCTV(\d{1,2})(\+)?(.*)$", _n)
                    if _m:
                        _num, _plus, _suf = _m.group(1), bool(_m.group(2)), _m.group(3)
                        if _num == "4":
                            _r = 4 if "欧洲" in _suf else 5 if "美洲" in _suf else 3
                        elif _num == "5" and _plus:
                            _r = 7
                        else:
                            _r = {"1": 0, "2": 1, "3": 2, "5": 6, "6": 8, "7": 9,
                                  "8": 10, "9": 11, "10": 12, "11": 13, "12": 14,
                                  "13": 15, "14": 16, "15": 17, "16": 18,
                                  "17": 19}.get(_num, 40)
                    else:
                        _tail = _re11.sub(r"^央视", "", _re11.sub(r"(?i)^CCTV", "", _n))
                        _r = next((_v2 for _k2, _v2 in _named.items()
                                   if _tail == _k2 or _tail.startswith(_k2)), 40)
                        if _tail.upper().startswith("CGTN"):
                            _r = 39.7
                        if _tail.upper() == "CETV4":
                            _r = 39.8
                _best = min(_best, _r)
            return _best
        _cslots11 = [_i for _i, _x in enumerate(deduped) if _grp11(_x) == "央视"]
        if _cslots11:
            _cents11 = [deduped[_i] for _i in _cslots11]
            _cfirst11 = {}
            for _j, _x in enumerate(_cents11):
                _cfirst11.setdefault(_norm11(_nm11(_x)), _j)
            _cord11 = sorted(range(len(_cents11)),
                             key=lambda _j: (_cctv_rank11(_cents11[_j]), _j))
            for _i, _j in zip(_cslots11, _cord11):
                deduped[_i] = _cents11[_j]
        # HW11-GRPORDER-20261217 分组序修复：按块首捕获的原分组首现序稳定
        # regroup（未知分组保持相对首现序排在已知分组之后，不丢弃），组内
        # 当前顺序一概不变；再把全表 _pos 按最终物理序单调重assign（用原
        # _pos 池排序后依次发放），使输出无论按物理序、_pos 序还是分组
        # min/max _pos 排，分组序都与部署前原样一致。根因：卫视重排把
        # 辽宁卫视克隆条目带入的辽宁地方 _pos 混进卫视 _pos 池、注入条目
        # 锚点 _pos 污染央视/卫视 _pos 分布，盒子按 _pos 排分组时两组垫底。
        # 显式强制分组序：央视第一、卫视第二、辽宁地方第三（异名已由
        # _grp11 归一：央视频道→央视、卫视频道→卫视、辽宁频道→辽宁地方），
        # 其余分组按捕获首现序相对排后
        _force11 = {"央视": 0, "卫视": 1, "辽宁地方": 2}
        _grank11 = {_g: _force11.get(_g, 3 + _i) for _i, _g in enumerate(_grp_order11)}
        for _g, _r in _force11.items():
            _grank11.setdefault(_g, _r)
        _next11 = 3 + len(_grp_order11)
        for _x in deduped:
            _g = _grp11(_x)
            if _g not in _grank11:
                _grank11[_g] = _next11
                _next11 += 1
        deduped[:] = sorted(deduped, key=lambda _x: _grank11[_grp11(_x)])
        if deduped and all(isinstance(_x.get("_pos"), (int, float)) for _x in deduped):
            _pool11 = sorted(_x["_pos"] for _x in deduped)
            for _x, _p in zip(deduped, _pool11):
                _x["_pos"] = _p
        else:
            for _i, _x in enumerate(deduped):
                _x["_pos"] = float(_i)
        # HW11-CCTVORDER-20261217 自检日志：新增台存活计数（部署日志直接可见）
        _new11 = [(_n, _u) for (_n, _g, _k, _a, _u) in _HW11_ITEMS if _k == "new"]
        _alive11 = [_n for (_n, _u) in _new11
                    if any(_nm11(_x) == _n and _url11(_x) == _u for _x in deduped)]
        _miss11 = [_n for (_n, _u) in _new11 if _n not in _alive11]
        print("HW11 new channels alive: %d/%d missing=%s" % (len(_alive11), len(_new11), _miss11))
        _all11 = [(_n, _u) for (_n, _g, _k, _a, _u) in _HW11_ITEMS]
        _aall11 = [_n for (_n, _u) in _all11 if any(_url11(_x) == _u for _x in deduped)]
        print("HW11 items alive: %d/%d" % (len(_aall11), len(_all11)))
        print("HW11 zte lines removed: %d" % _zte_removed11)
        # HW11-LOGOSYNC-20261217 块尾台标同步终检（分组/重排全部完成后再跑，
        # 保证同台多份多线台标一致；部署日志直接可见）
        _synced11, _miss_logo11, _win_miss11 = _sync_logos11()
        print("HW11 logos synced: %d entries, touched missing=%s"
              % (_synced11, _miss_logo11))
        print("HW11 all-lines logos missing (cctv/sat/liaoning): %s" % _win_miss11)
        print("HW11 cctv8k removed: %d, 1905 removed: %d"
              % (_cctv8k_removed11, _m1905_removed11))
    except Exception as _ex11:
        print("HW11 block error:", repr(_ex11))
"""

def _add_hw11(out):
    items = HW11_DATA + (HW11_EXTRA if HW11_EXTRA_UPGRADES else [])
    block = HW11_BLOCK.replace("_HW11_DEAD", repr(HW11_DEAD_URL)).replace("_HW11_ITEMS", repr(items))
    lines = out.splitlines(True)
    if MARK11 in out:
        if "HW11-CCTV16FIX-20261217" in out:
            print("py: v11 cctv16fix block already present, skip")
            return out
        for i, ln in enumerate(lines):
            if MARK11 in ln and "inject" in ln:
                indent = ln[:len(ln) - len(ln.lstrip(" "))]
                for j in range(i + 1, len(lines)):
                    if lines[j].rstrip("\n").startswith(indent + "except Exception"):
                        end = j + 1
                        if end < len(lines) and (lines[end].strip() == "pass"
                                                  or "HW11 block error" in lines[end]):
                            end += 1
                        blk = "".join((indent + l[4:]) if l.startswith("    ") else l
                                      for l in block.splitlines(True))
                        lines[i:end] = [blk]
                        print("py: v11 block replaced with cctv16fix version")
                        return "".join(lines)
                print("py: v11 old block end not found, abort (no change)")
                sys.exit(1)
        print("py: v11 mark found but block start not found, abort (no change)")
        sys.exit(1)
    for i, ln in enumerate(lines):
        if ln.strip() == "deduped.sort(key=sort_key)":
            indent = ln[:len(ln) - len(ln.lstrip(" "))]
            blk = "".join((indent + l[4:]) if l.startswith("    ") else l
                          for l in block.splitlines(True))
            lines.insert(i + 1, blk)
            print("py: v11 Huawei candidates block inserted")
            return "".join(lines)
    print("py: deduped.sort anchor not found, abort (no change)")
    sys.exit(1)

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


def _patch_hd9_rank(out):
    # HW11-CCTV16FIX-20261217 整段重写盒子旧 V8/V9 央视 rank 函数体为
    # 稳健版（与 HW11 _cctv_rank11 同口径）：旧 _hd9_sort 在 HW11 块后
    # 再排央视，rank 表缺数字尾部台、台名带前缀匹配失败给 40，会把
    # CCTV-16 4K奥林匹克甩到老故事后（2026-12-17 12:05 真机 036 位）。
    import re as _re_patch
    _named = ('{"风云足球": 22, "风云音乐": 23, "风云剧场": 24, '
              '"第一剧场": 25, "怀旧剧场": 26, "兵器科技": 27, '
              '"女性时尚": 28, "世界地理": 29, "卫生健康": 30, '
              '"发现之旅": 31, "电视指南": 32, "高尔夫网球": 33, '
              '"文化精品": 34, "央视台球": 22.5, "台球": 22.5, "书画": 36, '
              '"收藏天下": 37, "中学生": 38, "老故事": 39, '
              '"睛彩竞技": 39.1, "睛彩青少": 39.2, "睛彩篮球": 39.3, '
              '"国学频道": 39.4, "证券服务": 39.5, "百姓健康": 39.6, '
              '"女性": 28, "地理": 29}')
    _alias = ('{"综合": 0, "财经": 1, "综艺": 2, "国际": 3, "欧洲": 4, '
              '"美洲": 5, "体育": 6, "电影": 8, "军事": 9, '
              '"国防军事": 9, "电视剧": 10, "纪录": 11, "科教": 12, '
              '"戏曲": 13, "社会与法": 14, "新闻": 15, "少儿": 16, '
              '"音乐": 17, "奥林匹克": 18, "农业农村": 19}')
    def _body(_indent, _arg):
        _b = _indent + "    "
        _lines = [
            _b + "import re as _re9",
            _b + '_n = _re9.sub(r"[\\s\\-_]+", "", ' + _arg + ")",
            _b + '_n = _re9.sub(r"(高清|标清|HD|hd)$", "", _n)',
            _b + 'if "CCTV" in _n.upper(): _n = _n[_n.upper().index("CCTV"):]',
            _b + "_named = " + _named,
            _b + '_mk = _re9.match(r"(?i)CCTV(4K|8K)(真4K|真8K|超高清)?$", _n)',
            _b + 'if _mk: return -2 if _mk.group(1).upper() == "4K" else -1',
            _b + '_m = _re9.match(r"(?i)CCTV(\\d{1,2})(\\+)?(.*)$", _n)',
            _b + "if _m:",
            _b + '    _num, _plus, _suf = _m.group(1), bool(_m.group(2)), _m.group(3)',
            _b + '    if _num == "4":',
            _b + '        if "欧洲" in _suf: return 4',
            _b + '        if "美洲" in _suf: return 5',
            _b + "        return 3",
            _b + '    if _num == "16" and "4K" in _suf.upper(): return 17.5',
            _b + '    if _num == "5" and _plus: return 7',
            _b + '    _base = {"1": 0, "2": 1, "3": 2, "5": 6, "6": 8, "7": 9, '
                 '"8": 10, "9": 11, "10": 12, "11": 13, "12": 14, '
                 '"13": 15, "14": 16, "15": 17, "16": 18, "17": 19}',
            _b + "    if _num in _base: return _base[_num]",
            _b + "    return 40",
            _b + '_tail = _re9.sub(r"(?i)^CCTV", "", _n)',
            _b + '_tail = _re9.sub(r"^央视", "", _tail)',
            _b + "for _k, _v in _named.items():",
            _b + "    if _tail == _k or _tail.startswith(_k): return _v",
            _b + 'if _tail.upper().startswith("CGTN"): return 39.7',
            _b + 'if _tail.upper() == "CETV4": return 39.8',
            _b + "_alias = " + _alias,
            _b + "for _k, _v in _alias.items():",
            _b + "    if _tail == _k or _tail.startswith(_k): return _v",
            _b + "return 40",
        ]
        return "\n".join(_lines) + "\n"
    for _fname, _arg in (("_hd9_rank1", "str(_n)"), ("_hd_rank8", "_hd_nm(_x)")):
        _pat = _re_patch.compile(
            r"(?m)^([ ]*)def " + _fname + r"\([^)]*\):\n"
            r"(?:(?:\1[ ]+.*)?\n)*?(?=\1def |\Z)")
        def _repl(_mm, _arg=_arg, _fname=_fname):
            _indent = _mm.group(1)
            _param = "_n" if _fname == "_hd9_rank1" else "_x"
            return (_indent + "def " + _fname + "(" + _param + "):\n"
                    + _body(_indent, _arg))
        out = _pat.sub(_repl, out, count=1)
    return out

def patch_py():
    src = open(PY, encoding="utf-8").read()
    if MARK11 in src:
        out = _patch_hd9_rank(_add_hw11(src))
        # 盒子里旧 V8/V9 央视重排块（_hd9_sort 在 HW11 之后跑）同步新央视序，
        # 防它把 CCTV4K真4K/8K/16 4K/台球排回旧位置
        for _o, _n in (('"央视台球": 35', '"央视台球": 22.5, "台球": 22.5'),
                       ('return 20 if _mk.group(1).upper() == "4K" else 21',
                        'return -2 if _mk.group(1).upper() == "4K" else -1')):
            out = out.replace(_o, _n)
        if 'if _num == "16" and ("4K" in _suf.upper()' not in out:
            import re as _re_patch
            out = _re_patch.sub(r'(?m)^([ ]*)if _num == "5" and _plus: return 7$',
                                r'\1if _num == "16" and "4K" in _suf.upper(): return 17.5\n'
                                r'\1if _num == "5" and _plus: return 7', out)
        if out == src:
            print("py: v11 cctv16fix version already patched, skip")
            return
        shutil.copy2(PY, PY + ".bak-hd11cctv16fix")
        open(PY, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(PY, doraise=True)
        except Exception as ex:
            shutil.copy2(PY + ".bak-hd11cctv16fix", PY)
            print("py: syntax check failed, rolled back:", ex)
            sys.exit(1)
        print("py: upgraded to v11 cctv16fix version ok")
        return
    if MARK10 in src:
        shutil.copy2(PY, PY + ".bak-hd11")
        out = _add_hw11(src)
        open(PY, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(PY, doraise=True)
        except Exception as ex:
            shutil.copy2(PY + ".bak-hd11", PY)
            print("py: syntax check failed, rolled back:", ex)
            sys.exit(1)
        print("py: upgraded to v11 ok")
        return
    if MARK9 in src:
        shutil.copy2(PY, PY + ".bak-hd11")
        out = _add_hw11(_add_post_sort(src))
        open(PY, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(PY, doraise=True)
        except Exception as ex:
            shutil.copy2(PY + ".bak-hd11", PY)
            print("py: syntax check failed, rolled back:", ex)
            sys.exit(1)
        print("py: upgraded to v11 ok")
        return
    if MARK8 in src:
        anchor2 = '        kid = norm_name(e["tvg_id"])'
        if anchor2 not in src:
            print("py: anchor not found, abort (no change)")
            sys.exit(1)
        shutil.copy2(PY, PY + ".bak-hd11")
        if CCTV_BLOCK_V8 in src:
            out = src.replace(CCTV_BLOCK_V8, CCTV_BLOCK, 1)
        else:
            out = src.replace(anchor2, CCTV_BLOCK + anchor2, 1)
        out = _add_hw11(_add_post_sort(_add_post(out)))
        open(PY, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(PY, doraise=True)
        except Exception as ex:
            shutil.copy2(PY + ".bak-hd11", PY)
            print("py: syntax check failed, rolled back:", ex)
            sys.exit(1)
        print("py: upgraded to v11 ok")
        return
    if MARK7 in src:
        anchor2 = '        kid = norm_name(e["tvg_id"])'
        if anchor2 not in src:
            print("py: anchor not found, abort (no change)")
            sys.exit(1)
        shutil.copy2(PY, PY + ".bak-hd11")
        out = src
        _sat_old = '                if _snm == "辽宁卫视":\n                    e["_pos"] = _surv.get("_pos", 0) + 0.01\n'
        _sat_new = _sat_old + '                elif any(_surv.get(_gk) == "央视" for _gk in ("group", "group_title", "group-title", "groupTitle", "group_name", "groupname", "category", "genre")):\n                    e["_pos"] = _surv.get("_pos", 0) + 0.001\n'
        if _sat_old in out and "央视\" for _gk" not in out:
            out = out.replace(_sat_old, _sat_new, 1)
        out = out.replace(anchor2, CCTV_BLOCK + anchor2, 1)
        out = _add_hw11(_add_post_sort(_add_post(out)))
        open(PY, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(PY, doraise=True)
        except Exception as ex:
            shutil.copy2(PY + ".bak-hd11", PY)
            print("py: syntax check failed, rolled back:", ex)
            sys.exit(1)
        print("py: upgraded to v11 ok")
        return
    if MARK6 in src:
        if OLD_LOGO_BLOCK.strip() not in src:
            print("py: v6 logo block mismatch, abort (no change)")
            sys.exit(1)
        shutil.copy2(PY, PY + ".bak-hd11")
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
        out = _add_hw11(_add_post_sort(_add_post(out)))
        open(PY, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(PY, doraise=True)
        except Exception as ex:
            shutil.copy2(PY + ".bak-hd11", PY)
            print("py: syntax check failed, rolled back:", ex)
            sys.exit(1)
        print("py: upgraded to v11 ok")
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
    shutil.copy2(PY, PY + ".bak-hd11")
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
    out = _add_hw11(_add_post_sort(_add_post(out)))
    open(PY, "w", encoding="utf-8").write(out)
    try:
        py_compile.compile(PY, doraise=True)
    except Exception as ex:
        shutil.copy2(PY + ".bak-hd11", PY)
        print("py: syntax check failed, rolled back:", ex)
        sys.exit(1)
    print("py: upgraded to v11 ok")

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
