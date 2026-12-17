#!/usr/bin/env python3
"""Aggregate tvOS open-source apps into an AltStore/SideStore source JSON.

Every downloadURL points at the upstream project's own release asset.
Metadata (bundle ID / min OS) was verified from each IPA's Info.plist
(DTPlatformName=appletvos). Stdlib only; run by GitHub Actions daily.
"""
import json
import os
import re
import sys
import urllib.request

UA = {"User-Agent": "tvos-open-source-aggregator"}
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def fetch(url, as_json=True):
    headers = dict(UA)
    if TOKEN and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return json.loads(data) if as_json else data.decode("utf-8", "replace")


def clean_version(tag):
    v = tag.strip()
    v = re.sub(r"^(release/|beta-|ipa-|v)", "", v)
    return v


# Apps taken from an upstream AltStore source (already tvOS-filtered there).
UPSTREAM_SOURCES = [
    ("Stremio", "https://gorlev.github.io/stremio-altstore/stremio-tvos.json"),
    ("NuvioTVOS", "https://raw.githubusercontent.com/bobsupra/NuvioTVOS/main/apps.json"),
    ("AIOStreams", "https://raw.githubusercontent.com/wizaarddlabs/aiostreams-ios/altstore/altstore-tvos.json"),
]

# Apps tracked via GitHub Releases: pick tvOS IPA assets by regex.
# name, repo, asset regex, bundleIdentifier, developer, subtitle, description, minOS, icon owner
GITHUB_APPS = [
    ("Provenance", "Provenance-Emu/Provenance", r"Provenance-.*-tvOS\.ipa$",
     "org.provenance-emu.provenance", "Provenance-EMU",
     "多系统复古模拟器", "60+ 复古主机模拟器：NES/SNES/N64/PS1/GBA 等，支持手柄与 RetroAchievements。", "17.6", "Provenance-Emu"),
    ("Yattee", "yattee/yattee", r"Yattee-.*-tvOS\.ipa$",
     "stream.yattee.app", "Yattee",
     "YouTube 第三方客户端", "隐私向 YouTube/Invidious/Piped 客户端，支持 SponsorBlock。", "18.0", "yattee"),
    ("Plozz", "brandomoore/Plozz", r"Plozz-tvos-unsigned\.ipa$",
     "com.thatcube.Plozz.selfbuild", "Brandon Moore",
     "Jellyfin/Plex/Emby/IPTV 播放器", "合并 Jellyfin、Plex、Emby 与 SMB/WebDAV/NFS 网络共享，支持 M3U/Xtream IPTV。", "18.0", "brandomoore"),
    ("Streamyfin", "streamyfin/streamyfin", r"streamyfin-ios-tv\.ipa$",
     "com.fredrikburmester.streamyfin", "Streamyfin",
     "Jellyfin 客户端", "Jellyfin 影视客户端，支持下载与离线播放。", "16.4", "streamyfin"),
    ("Plezy", "edde746/plezy", r"plezy-tvos\.ipa$",
     "com.edde746.plezy", "edde746",
     "Plex/Jellyfin/Emby 客户端", "多媒体服务器客户端，广编解码支持（HEVC/AV1/VP9），带直播电视。", "18.0", "edde746"),
    ("Rivulet", "l984-451/Rivulet", r"^Rivulet\.ipa$",
     "com.gstudios.rivulet", "Gurley Studios",
     "Plex/Jellyfin/Emby/直播电视", "为 Apple TV 原生设计的媒体客户端，支持 M3U/Xtream 直播源。需 tvOS 26。", "26.0", "l984-451"),
    ("Bluebox", "BCYAYAY14/bluebox", r"Bluebox-tv-[\d.]+\.ipa$",
     "app.bluebox.Bluebox.tv", "BCYAYAY14",
     "Stremio 插件影视播放器", "Netflix 风格播放器：Stremio 插件、种子、Jellyfin/Emby/Plex、WebDAV。tvOS 版为 beta。", "18.0", "BCYAYAY14"),
    ("Noonix TV", "dzeliks/noonix-tv", r"Noonix-TV-.*-tvos\.ipa$",
     "io.github.dzeliks.noonix-tv", "dzeliks",
     "客厅媒体播放器", "跨平台客厅媒体播放器。需 tvOS 26。", "26.0", "dzeliks"),
    ("AerioTV", "jonzey231/AerioTV", r"Aerio_tvOS_.*\.ipa$",
     "app.molinete.aerio", "jonzey231",
     "IPTV 客户端", "原生 IPTV 客户端：EPG 节目单、DVR 录制、Dispatcharr/Xtream/M3U、多画面。", "18.0", "jonzey231"),
    ("BilibiliLive", "yichengchen/ATV-Bilibili-demo", r".*\.ipa$",
     "com.etan.tv.BilibiliLive", "yichengchen",
     "B站 tvOS 客户端", "哔哩哔哩第三方客户端：扫码登录、推荐/排行/搜索、直播、弹幕、HDR。nightly 构建。", "16.0", "yichengchen"),
    ("TwitchUnblock", "MXFia19/TwitchUnblock", r"TwitchUnblockTV.*\.ipa$",
     "com.mxfia19.TwitchUnblockTV", "MXFia19",
     "Twitch 客户端", "Twitch 第三方客户端，带聊天。tvOS 版为测试构建。", "16.0", "MXFia19"),
    ("MAME4tvOS", "yoshisuga/MAME4iOS", r"MAME4tvOS-.*-250\.ipa$",
     "com.example.mame4ios", "MAME4iOS",
     "街机模拟器", "MAME 街机模拟器（romset 0.250），2000+ 街机游戏，支持手柄。", "13.4", "yoshisuga"),
]


def github_app(entry):
    name, repo, pattern, bundle, dev, subtitle, desc, min_os, owner = entry
    releases = fetch(f"https://api.github.com/repos/{repo}/releases?per_page=30")
    versions = []
    rx = re.compile(pattern)
    for rel in releases:
        if rel.get("draft"):
            continue
        for asset in rel.get("assets", []):
            if rx.search(asset["name"]):
                version = clean_version(rel["tag_name"])
                m = re.search(r"(\d+\.\d+\.\d+)", asset["name"])
                if name == "TwitchUnblock" and m:
                    version = m.group(1)
                if name == "BilibiliLive":
                    version = "1.0"
                # match CFBundleShortVersionString inside the IPA
                version = re.sub(r"-beta\.\d+$", "", version)
                if name == "Rivulet":
                    version = re.sub(r"-\d+$", "", version)
                if name == "Plozz":
                    dm = re.search(r"(\d{4}\.\d{2}\.\d{2})", rel.get("name") or "")
                    if dm:
                        version = dm.group(1)
                versions.append({
                    "version": version,
                    "date": (rel.get("published_at") or "")[:10],
                    "localizedDescription": (rel.get("name") or rel["tag_name"]),
                    "downloadURL": asset["browser_download_url"],
                    "size": asset["size"],
                    "minOSVersion": min_os,
                })
                break
        if len(versions) >= 5:
            break
    if not versions:
        raise RuntimeError(f"no tvOS IPA asset found for {repo}")
    return {
        "name": name,
        "bundleIdentifier": bundle,
        "developerName": dev,
        "subtitle": subtitle,
        "localizedDescription": desc,
        "iconURL": f"https://github.com/{owner}.png",
        "tintColor": "007AFF",
        "versions": versions,
    }


def retroarch_app():
    page = fetch("https://docs.libretro.com/guides/install-ios/", as_json=False)
    m = re.search(r"https://buildbot\.libretro\.com/stable/([\d.]+)/apple/tvos-arm64/RetroArchTV\.ipa", page)
    if not m:
        raise RuntimeError("RetroArch stable tvOS URL not found in docs")
    url, version = m.group(0), m.group(1)
    req = urllib.request.Request(url, headers=UA, method="HEAD")
    with urllib.request.urlopen(req, timeout=30) as r:
        size = int(r.headers["Content-Length"])
        date = r.headers.get("Last-Modified", "")
    from email.utils import parsedate_to_datetime
    try:
        date = parsedate_to_datetime(date).strftime("%Y-%m-%d")
    except Exception:
        date = "2025-01-01"
    return {
        "name": "RetroArch",
        "bundleIdentifier": "com.libretro.dist.tvos.RetroArch",
        "developerName": "Libretro",
        "subtitle": "全能模拟器前端",
        "localizedDescription": "Libretro 模拟器前端，内置全部 tvOS 核心，带 WebDAV 传 ROM。包较大（约 400MB）。",
        "iconURL": "https://github.com/libretro.png",
        "tintColor": "007AFF",
        "versions": [{
            "version": version, "date": date,
            "localizedDescription": f"RetroArch {version} stable (tvOS)",
            "downloadURL": url, "size": size, "minOSVersion": "13.0",
        }],
    }


def upstream_app(name, url):
    data = fetch(url)
    for app in data.get("apps", []):
        if app.get("name", "").lower().startswith(name.lower().split()[0].lower()):
            app = dict(app)
            app["versions"] = (app.get("versions") or [])[:5]
            return app
    raise RuntimeError(f"{name} not found in {url}")


def main():
    previous = {}
    if os.path.exists("apps.json"):
        try:
            for a in json.load(open("apps.json")).get("apps", []):
                previous[a["bundleIdentifier"]] = a
        except Exception:
            pass

    apps, failures = [], []
    jobs = [(n, lambda n=n, u=u: upstream_app(n, u)) for n, u in UPSTREAM_SOURCES]
    jobs += [(e[0], lambda e=e: github_app(e)) for e in GITHUB_APPS]
    jobs.append(("RetroArch", retroarch_app))

    for name, job in jobs:
        try:
            app = job()
            apps.append(app)
            print(f"OK {name} {app['versions'][0]['version']}")
        except Exception as e:
            failures.append(f"{name}: {e}")
            print(f"FAIL {name}: {e}", file=sys.stderr)
            # keep previous entry so one upstream outage doesn't drop the app
            for bundle, old in previous.items():
                if old.get("name") == name:
                    apps.append(old)
                    print(f"  kept previous {name}")

    if not apps:
        sys.exit("no apps collected")
    source = {
        "name": "tvOS 开源软件合集",
        "identifier": "io.github.dongxipaopao.tvos-open-source",
        "subtitle": "Apple TV 开源应用聚合订阅",
        "description": "聚合有 tvOS 未签名 IPA 发布的开源应用：模拟器、影视播放、IPTV、YouTube/B站/Twitch 客户端等。下载链接直达各项目上游发布，不二次打包。导入 SideTVstore Sources 后即可安装到 Apple TV。",
        "iconURL": "https://github.com/dongxipaopao.png",
        "website": "https://github.com/dongxipaopao/tvos-open-source",
        "sourceURL": "https://raw.githubusercontent.com/dongxipaopao/tvos-open-source/main/apps.json",
        "apps": apps,
        "news": [],
    }
    with open("apps.json", "w", encoding="utf-8") as f:
        json.dump(source, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"wrote apps.json with {len(apps)} apps, {len(failures)} failures")


if __name__ == "__main__":
    main()
