[app]

# 应用标题（可以在电视上显示）
title = 电视视频播放器

# 包名和域名（保持英文，别用中文）
package.name = tvplayer
package.domain = org.example

source.dir = .

# 必须包含的文件后缀（加了 ttc 字体、json 配置、以及常见视频/字幕格式）
source.include_exts = py,png,jpg,kv,atlas,ttf,ttc,json,mp4,mp3,srt,ass

# 版本号
version = 0.1

# 核心依赖：播放视频必须加上 ffpyplayer 和 pyjnius，否则黑屏没声音
requirements = python3,kivy,ffpyplayer,pyjnius

# 强制横屏（电视通常都是横屏）
orientation = landscape
fullscreen = 1

# 安卓权限：允许联网（看在线视频）和读写本地文件（看本地视频）
android.permissions = INTERNET, android.permission.READ_EXTERNAL_STORAGE, android.permission.WRITE_EXTERNAL_STORAGE

# 接受协议
android.accept_sdk_license = True

# 强制使用老版本构建工具
android.build_tools = 30.0.3

# 关于 NDK：我把它注释掉了，让云端自动下载合适的版本，强制写 19b 现在大概率会报错。
# 如果云端自动下载报错，再取消下面这行的注释并改成 25b。
# android.ndk = 25b

# API 版本
android.api = 30
android.minapi = 19