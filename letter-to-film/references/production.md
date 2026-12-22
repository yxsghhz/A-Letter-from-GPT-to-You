# 本地制作

命令均从技能根目录运行，也可以向脚本传绝对路径。用独立的私人目录保存数据、成片和样片。每次使用新的输出目录，避免误覆盖。建议 Python 3.11、Node.js 20+、FFmpeg 与 ffprobe。FFmpeg 需有 libx264 编码器。首次安装依赖需要联网，渲染过程无需上传素材。

```sh
python -m pip install -r requirements.txt
npm install
npx playwright-core install chromium
python scripts/render.py examples/letter.json renders/proof --mode proof
python scripts/render.py examples/letter.json renders/full --fast
```

Windows 有标准路径的 Edge 可跳过浏览器安装。其他浏览器可把 BROWSER_PATH 设成 Chrome 或 Chromium 可执行文件路径。执行前确认浏览器来源可信。不要把私人目录设为 skill 根目录。

## 输入

UTF-8 JSON 包含 title（窗口标题）、to（封面短称呼）、sender（封面署名）、date（点分日期）、salute（内页露出的一句短问候）和 pages。每一页是有序的内容块数组。顺序按定稿，页码自动生成。最小例子见 [letter.json](../examples/letter.json)。

| 块 | 用途 |
|---|---|
| `{"p":"一段正文。" }` | 普通段落。每段一个对象 |
| `{"title":"写给春天"}` | 第一页手写标题，宜短 |
| `{"quote":"你以前说过的一句话。"}` | 引语，细竖线标识 |
| `{"accent":"一处强调。"}` | 朱色正文 |
| `{"pull":"一句值得停一停的话。"}` | 适合留白页的大字 |
| `{"images":["photos/harbor.jpg"],"height":330,"caption":"离港的那天"}` | 1–3 张 PNG、JPEG 或 WebP。路径相对于 JSON，完整图像以原始字节嵌入。高度 80–700，通常 260–400 |
| `{"code":"一行示例","caption":"说明"}` | 独立的等宽摘录 |
| `{"signature":"阿遥\n九月"}` | 右下落款，换行分隔姓名与日期 |

一个对象只用一种内容块。正文、引语等用纯文本，不放 HTML 或 Markdown。图片和 code 的说明是补充信息，不计入正文对照。仅对自己核对过的清单运行脚本，清单可以引用本机文件。保持封面称呼约 2–6 个汉字，长句移到正文。

## 控制输出

- `--mode web` 只生成离线 HTML。用 `--system-fonts` 可跳过内嵌字体，字体回退依赖浏览器所在设备。默认使用 Fontsource 的霞鹜文楷 TC 和马善政，随网页内嵌字体许可。
- `--mode proof` 生成 HTML、封面和带背景的 1080 × 1920 JPG 校样。浏览器会尝试微调字号与段距。若出现 too full、边缘裁切、小于约 28 的字号或连续两页差异过大，优先重新分段或减小配图高度。检查每张图片是否可读。
- 默认 full 生成 letter.html、cover.jpg、pages 目录内的 1800 × 3000 PNG 和 letter.mp4。附加 `--fast` 另存 preview.mp4。硬件与驱动支持时可选 `--encoder nvenc`，出错时用默认 CPU 路径重跑。
- `--cpm 330` 控制慢读停留。脚本按每页显示字符数乘 60 再除以 cpm，增加约 1.2 秒，最少 10 秒。长英文、数学公式和照片需要不同的停留时间，请试读后调节。输出为 25 fps、H.264、竖屏 1080 × 1920。没有背景音乐、声音或字幕轨。
- 阅读界面可点击火漆、左右键翻页、水平滑动、放大文字及查看原图。画面和转场在 scripts/template.html、scripts/movie.py 中调整。改动纸张比例或分辨率时同步调整 capture.cjs 的定位、movie.py 的纸面范围与验收值。

## 核验

浏览器捕获会等待字体与图片解码，检测溢出，渲染器核对 JSON 与 DOM 正文。它无法知道 JSON 是否已漏掉原信内容，仍需和定稿复核。视频脚本会检查单视频流与时长。额外抽检可用下列命令。

```sh
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate:format=duration -of json renders/full/letter.mp4
ffmpeg -v error -ss 8.8 -i renders/full/preview.mp4 -frames:v 1 renders/turn.png
```

若 CSS 字体加载失败，先确认 npm 依赖可解析。若缺中文字形，安装有这些字形的字体再渲染，并在目标设备查看。脚本不自动替换或翻译专名。
