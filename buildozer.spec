[app]
title = 网易云音乐解析器
package.name = neteasemusic
package.domain = com.example
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy,requests,hostpython3
orientation = portrait
osx.python_version = 3
osx.kivy_version = 2.1.0
fullscreen = 0
android.api = 31
android.minapi = 21
android.sdk = 31
android.ndk = 25b
android.gradle_dependencies = []
android.archs = arm64-v8a
android.accept_sdk_license = True
android.enable_androidx = True
android.keep_uuid = True
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1

[email]
[email:method]
# Leave empty
