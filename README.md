# 网易云音乐解析器 - Android APK

Kivy GUI 应用，输入网易云链接获取歌曲播放地址。

## 从源码构建 APK

### 方法一：GitHub Actions（推荐，无需本地环境）

1. 将项目推送到 GitHub 仓库
2. 进入仓库 → Actions → "Build Android APK" → 点击 "Run workflow"
3. 等待约 20-30 分钟，构建完成后在 Artifacts 下载 APK

### 方法二：本地 Buildozer（需要 Linux）

```bash
git clone <仓库地址>
cd NeteaseMusicApp
pip install buildozer cython
buildozer android debug
```

APK 将在 `bin/` 目录下生成。

## 使用说明

1. 输入网易云歌曲链接（如 `https://music.163.com/song?id=569213220`）或纯歌曲ID
2. 点击"解析"按钮
3. 复制播放链接，在浏览器打开即可播放
