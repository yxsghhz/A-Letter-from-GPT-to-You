# 纸上来信 · Letter to Film

从几段回忆、一封旧信或一组照片出发，做一封可以亲手拆开的信。

![虚构示例的信封、正文与翻页](examples/preview.jpg)

`letter-to-film` 是一个中文 Codex Skill，也可以独立运行渲染脚本。写作由对话中的助手完成，脚本读取你整理好的本地 JSON，导出网页、高清信纸和两种节奏的静音翻页视频。

## 在 Codex 中使用

将仓库根目录保存为 `$CODEX_HOME/skills/letter-to-film`，默认位置为 `~/.codex/skills/letter-to-film`。确认目录内直接包含 [SKILL.md](SKILL.md)。在这个目录内安装下文列出的依赖，然后在新对话里试试下面的请求。

> 用 $letter-to-film 给一起搬过三次家的室友写封信。只用我给你的日记和照片，把第一次煮糊的那锅饭写进去。请做成能拆信的网页，附逐页截图和一段静音翻页视频。

> 用 $letter-to-film 排版附件里的原信。不要改字，把海边那张照片放在倒数第二页，另做一版每页 4 秒的快览。

## 本地试跑

准备 Python 3.11、Node.js 20 或更高版本、FFmpeg 和 ffprobe。建议在独立的 Python 环境中操作。以下命令从仓库根目录执行。

```sh
python -m pip install -r requirements.txt
npm install
npx playwright-core install chromium
python scripts/render.py examples/letter.json renders/demo --fast
```

Windows 上已安装标准路径的 Edge 时可跳过第三条命令。也可以将 BROWSER_PATH 指向可用的 Chrome 或 Chromium。请使用新的输出目录，避免覆盖已有成片。

| 文件 | 用途 |
|---|---|
| letter.html | 离线打开，点击火漆拆信，可翻页、放大和查看原图 |
| cover.jpg | 1080 × 1920 信封封面 |
| pages/*.png | 1800 × 3000 信纸原图 |
| letter.mp4 | 1080 × 1920，25 fps，按字数停留的静音 H.264 视频 |
| preview.mp4 | 可选快览，每页停留 4 秒 |

复制 [虚构示例](examples/letter.json) 到私人工作区，并在任意两段文字之间插入下列对象，就能放入自己的照片。图片路径相对于 JSON。

```json
{"images":["photos/seaside.jpg"],"height":340,"caption":"风停下来的那一刻。"}
```

更多参数和版面检查方法见 [制作说明](references/production.md)。仅需预览时使用 `--mode proof`，只要网页时使用 `--mode web`。渲染器不会自行读取聊天记录，也不使用语音合成。

## 分享前

网页包含原始图片字节和完整信件，请只分享给预期的收件人。不要提交自己的输入清单、聊天记录、素材或成片。示例中的人物、日期与经历均为虚构。

网页使用 Fontsource 分发的 LXGW WenKai TC 和 Ma Shan Zheng，构建时随字体嵌入相应的 SIL Open Font License 声明。第三方依赖及自备素材各自遵循原有许可。
