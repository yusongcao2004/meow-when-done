# meow-when-done

[English](README.md) · 简体中文 · [Deutsch](README.de.md)

让你的 AI 编程 agent 完成时喵一声。

每当你的 agent（Claude Code、Codex、Cursor 等）完成一个任务，它就会随机播放一声猫叫。30 段短音频随机挑选，所以永远听不腻。

试听和安装：https://yusongcao2004.github.io/meow-when-done/

## 快速安装（Claude Code）

```bash
curl -fsSL https://raw.githubusercontent.com/yusongcao2004/meow-when-done/main/install.sh | bash
```

然后重启 Claude Code，让 hook 加载。完成一个任务，你就会听到一声喵。

安装脚本会：
1. 把 30 段猫叫下载到 `~/.meow-when-done/sounds/`
2. 安装一个小播放脚本 `~/.meow-when-done/play-random-meow.sh`
3. 在 `~/.claude/settings.json` 里加一个 `Stop` hook（合并写入，不会动你已有的 hooks）

## 工作原理

每次 agent 回复完，Claude Code 都会触发一个 [`Stop` hook](https://code.claude.com/docs/en/hooks)。这个 hook 运行播放脚本，脚本从 sounds 文件夹里随机挑一个 `*.mp3`，以分离、非阻塞的方式播放。没有后台常驻进程，除了系统自带的音频播放器之外没有任何依赖。

## 附赠：屏幕上弹出一只猫

agent 完成时，屏幕中央还会弹出一只猫：它以 2 倍大小出现，迅速缩到 1 倍（0.17 秒），停留（0.67 秒），然后一边变回 2 倍一边淡出（1 秒）。这一部分是尽力而为的：它需要带 Tk 和 Pillow 的 `python3`，缺少时会静默跳过（猫叫照常播放）。安装脚本会放入 `celebrate.png` 和 `celebrate.py`，并尝试帮你装好 Pillow。大小和时间可以在 `celebrate.py` 里调（`BASE`、`ENTER_MS`、`HOLD_MS`、`EXIT_MS`），也可以把 `celebrate.png` 换成你自己的图片。

## 其他 agent（Codex、Cursor、Gemini CLI 等）

这个机制不依赖特定 agent：在你的 agent 的“完成”事件上运行 `~/.meow-when-done/play-random-meow.sh` 即可。把它接到你的工具提供的任何完成或通知 hook 上。这个脚本是自包含的，并且跨平台。

## 手动设置（没有 `python3`，或自定义 agent）

把下面的内容加到 `~/.claude/settings.json` 的 `Stop` hooks 里：

```json
{
  "hooks": {
    "Stop": [
      { "matcher": "", "hooks": [
        { "type": "command", "command": "/ABSOLUTE/PATH/.meow-when-done/play-random-meow.sh", "async": true, "timeout": 5 }
      ] }
    ]
  }
}
```

## 用你自己的视频做一套音效

有一段满是你家猫叫声的视频？用附带的 [`cat-meow-extractor/`](cat-meow-extractor/) 工具把它做成一套音效。它通过频谱分析（而不只是静音检测）找出每一声猫叫，保留完整的叫声（包括开头和结尾），每声导出一个 MP3，另外还有一张带标记的频谱图和一个可以手动修正的 `segments.txt`。

```bash
# needs: ffmpeg, python3, numpy, scipy   (Pillow optional, for the spectrogram)
python3 cat-meow-extractor/scripts/extract_cat_meows.py my-cat-video.mp4 --out my_meows
```

然后把生成的 `*.mp3` 放进你的 sounds 文件夹，播放器会自动用上它们，不需要重启：

```bash
cp my_meows/*.mp3 ~/.meow-when-done/sounds/
```

常用参数：`--threshold`（调低可以捕捉更轻的猫叫）、`--pad`（开头/结尾的秒数）、`--join-gap`（合并被短暂停顿分开的叫声）、`--segments corrected.tsv`（按手动挑选的精确时间戳导出）、`--normalize`（统一响度）。完整说明见 [`cat-meow-extractor/SKILL.md`](cat-meow-extractor/SKILL.md)。

它也打包成了一个 Codex skill（`$cat-meow-extractor`）：把这个文件夹放进你的 Codex skills，然后让它从视频里提取完整的猫叫。不只是猫：任何短的 `.mp3` 都可以。换成狗叫、气喇叭，或者你自己的声音都行。

## 跨平台播放

播放器会依次尝试：`afplay`（macOS）→ `mpg123` → `ffplay` → `mpv` → `cvlc`（Linux）。在 Linux 上如果一个都没有，装其中任意一个即可。

## 卸载

```bash
curl -fsSL https://raw.githubusercontent.com/yusongcao2004/meow-when-done/main/uninstall.sh | bash
```

## 许可证

- 代码（脚本、页面）：[MIT](LICENSE)
- 音频（`sounds/*.mp3`）：[CC0 1.0](sounds/LICENSE-CC0.txt)，属于公有领域，可以用于任何用途。
