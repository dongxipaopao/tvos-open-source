# tvOS 开源软件合集

Apple TV 开源应用聚合订阅（AltStore / SideStore source 格式），可导入 SideTVstore 的 Sources 后直接安装到 Apple TV。

## 订阅链接

```
https://raw.githubusercontent.com/dongxipaopao/tvos-open-source/main/apps.json
```

SideTVstore → Sources → + → 粘贴链接。

## 应用清单（16 个）

| 应用 | 用途 |
|---|---|
| Stremio | 影视聚合，装插件看片 |
| NuvioTVOS | Plex/Jellyfin/IPTV/Stremio 插件播放器 |
| AIOStreams | AIOStreams 影视聚合客户端 |
| Bluebox | Stremio 插件/种子/Jellyfin/Plex 播放器（tvOS beta） |
| Plozz | Jellyfin/Plex/Emby/SMB/WebDAV/IPTV 播放器 |
| Streamyfin | Jellyfin 客户端 |
| Plezy | Plex/Jellyfin/Emby 客户端 |
| Rivulet | Plex/Jellyfin/Emby/直播电视（需 tvOS 26） |
| Noonix TV | 客厅媒体播放器（需 tvOS 26） |
| AerioTV | IPTV 客户端（EPG/DVR/Xtream/M3U） |
| Yattee | YouTube 第三方客户端 |
| BilibiliLive | B站客户端（弹幕/直播/HDR） |
| TwitchUnblock | Twitch 客户端（tvOS 测试版） |
| Provenance | 多系统复古模拟器 |
| RetroArch | 全能模拟器前端（包约 400MB） |
| MAME4tvOS | 街机模拟器 |

## 说明

- 所有下载链接直达各项目上游发布（GitHub Releases / 官方 buildbot / 上游订阅），不二次打包、不托管 IPA。
- 每个应用的 tvOS 包均已核实（Info.plist 平台为 appletvos）。
- GitHub Actions 每天自动刷新版本；单个上游故障时保留上一版条目。
- IPA 均为未签名，安装时由 SideTVstore 用你的证书签名。
