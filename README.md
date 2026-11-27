# live-m3u

两个直播源文件，用途不同：

## live.m3u — 全合并静态版（日常备用订阅用这个）

```
https://raw.githubusercontent.com/shaoyesan7/live-m3u/main/live.m3u
```

- 共 **1947 条**：辽宁电信 118 + hrtv 52 + 综合源 + 蝴蝶精选 + 咪咕 47 + jackTV 过滤版，全部合并成一个订阅
- 合并规则与盒子 Threadfin 同源：电信优先、同名去重（电信在时补充源同名条目让路）、回看与台标保留、央视组排序
- 文件头已绑定节目单（my-epg 的 epg.xml.gz，每天自动更新两次），添加订阅时不用另填 EPG
- **静态文件，不自动更新**：源头有大变化时重新打包推送。定位是 Threadfin 的备胎——盒子不在或 Threadfin 出问题时顶上

## live-original.m3u — 原版存档

```
https://raw.githubusercontent.com/shaoyesan7/live-m3u/main/live-original.m3u
```

2026-11-05 搭建的综合源原版（1133 条），2026-11-27 从 my-epg 仓库历史中原样恢复。只存档，内容不再改动。

## ⚠️ 注意

这两份都是给播放器**直接订阅**用的，**不要注册进 Threadfin**——Threadfin 继续用 my-epg 里各源分开的版本（它的合并逻辑在盒子本地跑，规则不同，混用会出问题）。
