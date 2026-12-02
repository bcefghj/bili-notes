# 制作一场新的访谈

先记录 B站原标题、BV、当前分 P 的 CID 与时长、北京时间发布日期。在单独工作目录保存每一期的材料。下列命令从技能根目录运行，`EP` 指向本期。

```sh
EP="$PWD/work/my-interview"
mkdir -p "$EP"/{raw,assets,source,deliverables}
```

## 1. 取得带时间的发言

先看播放器字幕、发布者时间轴及原片底栏。外部逐字稿须核对是否为同一剪辑版。抽查开头、中段、结尾实际发言，记录对应的原片时间。简介、切片和播放量都不足以支撑整期文字稿。

若已有 B站 BCC 字幕 JSON（顶层有 `body`），用本片实际时长替换示例值。发布方提供 JSON3 时改用 `scripts/import_json3.py`，参数相同。MLX Whisper 已经输出 `segments` 时可以直接导出。

```sh
python scripts/import_bcc.py "$EP/raw/subtitle.json" "$EP/raw/segments.json" --duration 3904
python scripts/transcript.py "$EP/raw/segments.json" "$EP/deliverables/全片字幕.md" \
  --duration 3904 --title '本期原标题｜全片字幕' --source-note 'B站字幕，已抽查三处时间。' \
  --source-url 'https://www.bilibili.com/video/BV1S9u16KETq/'
```

缺字幕才走音频路径。在 Apple Silicon 上启用 `asr-mlx`，有本地音频时直接转写。模型首次使用须下载。音频和静帧都写入文件，可全程静音。

```sh
conda run -n asr-mlx python scripts/bilibili_media.py BV1S9u16KETq --output "$EP/work/media" --audio
conda run -n asr-mlx mlx_whisper "$EP/work/media/audio.m4a" \
  --model mlx-community/whisper-large-v3-turbo-q4 --language zh \
  --output-dir "$EP/raw" --output-name asr --output-format json --verbose False
```

记录字幕或模型来源到 `raw/transcript-origin.json`，样例见 TIM 输入包。保留原始输入、明确的专名校正和真实抽查范围。浏览器会话或临时媒体地址只在本地使用。公开流取不到时可接用户已有音频、字幕与静帧。

## 2. 选章节、取图、写两份不同的笔记

先找读者可能记得的一个具体问题，沿字幕追到回答和例子。正文里写清谁在什么条件下作了什么选择，用最接近这段发言的秒数。术语第一次影响理解时再解释。精简稿另选几段足以决定要不要观看的内容。使用 [编辑与版式标准](editorial.md) 逐章取舍。

```sh
conda run -n asr-mlx python scripts/bilibili_media.py BV1S9u16KETq \
  --output "$EP/assets" --frames 58 825 3670
```

用照片、演示或屏幕底栏帮助定位。反复出现的同一机位，挑能解释内容的画面。图注具体到场景和原片时间。把正文和配图说明存入 `notes.json`，字段见 [数据格式](runtime.md)。TIM 的完整编辑输入在技能包的 `demo/tim-inputs.zip`。

## 3. 构建、回看和交付

```sh
conda run -n latex-pdf python scripts/render_notes.py "$EP"
conda run -n latex-pdf python scripts/build.py "$EP" --discover-layout
conda run -n latex-pdf python scripts/build.py "$EP"
```

连续排版首次编译时用 `--discover-layout` 记录实际章首页、图页与页数。第二次普通构建会按记录独立核验。可在 `source/` 微调 LaTeX；再次执行 `render_notes.py` 会从编辑输入重写正文。输出位于 `output/pdf/` 和 `output/review/`。用三道与本期相关的问题从目录找到正文、对应图片和原片秒数。逐页打开 PNG，复核截图可读性、标题孤行、页底留白、缺字和表格断行。换字体后重看分页。

按 B站发布日期与原标题命名三个阅读文件，例如 `2025-10-10 【正片】影视飓风TIM×罗永浩！用影像打开世界的梦想家｜图文伴读.pdf`。另外两种后缀为 `｜全片字幕.md` 和 `｜精简笔记.pdf`。归档保留 notes.json、时间依据和原始 LaTeX，方便修改后重建。
