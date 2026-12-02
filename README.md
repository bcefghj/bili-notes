# bili-notes · B站访谈学习笔记

一场三小时的访谈，怎样回到嘉宾讲某个决定的那一分钟？`bili-notes` 把一集拆成可点击的原片时间、保留原话的文字稿，以及两种阅读节奏不同的 PDF。适合用 Codex 等支持 Agent Skills 的本地助手整理中文访谈。

**先看一份成品**　影视飓风 TIM 回忆高中替同学拍毕业视频；胡渊鸣解释如何在显存里装下十亿个粒子。两期都附原片跳转、字幕节选、完整伴读和三页回顾。[十期案例与下载](gallery/README.md) · [TIM 伴读 PDF](gallery/BV1B5xkzPEhx/guide.pdf) · [胡渊鸣精简 PDF](gallery/BV1XmtyzKEzQ/recap.pdf)

[![TIM 样张，左页是带原片时间的索引，右页是连续排版的访谈正文](gallery/tim-preview.jpg)](gallery/BV1B5xkzPEhx/guide.pdf)

## 发给别人用

在对方的项目目录执行下面的命令。安装后，在该项目打开 Codex，输入示例请求。[Codex 技能发现机制](https://developers.openai.com/codex/skills/) · [skills CLI](https://github.com/vercel-labs/skills)

```sh
npx skills add bcefghj/bili-notes --skill bili-notes --agent codex -y
```

> 用 $bili-notes 整理这场访谈：https://www.bilibili.com/video/BV1B5xkzPEhx/ 。优先使用字幕，输出带时间的原话 Markdown、图文伴读和几页回顾 PDF。把三份文件放进当前项目。

也可以把[轻量技能包](downloads/bili-notes.zip)发给别人。解压到项目的 `.agents/skills/`，最终路径应是 `.agents/skills/bili-notes/SKILL.md`。解压目录已经包含脚本、模板、参考资料和 TIM 重建输入。共享项目直接提交这个目录即可。下载校验、免 GitHub 下载入口和其他 Git 托管方式见 [分发说明](DISTRIBUTION.md)。

## 三种成品

| 打开它的人想做什么 | 文件 | 在里面能找到什么 |
|---|---|---|
| 搜原话、摘录或自己再处理 | 全片字幕.md | 一行一个时间和发言，保留口语与重复。来源与校正范围只写在页首 |
| 边看边查，或从某段接着看 | 图文伴读.pdf | 点目录进正文，点时间回原片；问题、经过、术语解释和关键场景放在一起 |
| 看前挑片段，看后回忆案例 | 精简笔记.pdf | 独立选段、核心取舍和时间表。案例库中的精简稿均为三页 |

每集独立输出。文件名采用 B站发布日期、原标题和文件类型。仓库展示的字幕是短节选，制作完整一期时可从全片字幕导出 Markdown。

## 先复现，再处理新片

以下从仓库根目录执行。已有 Conda 的 Apple Silicon Mac 可用固定的系统依赖清单，其他平台用通用环境规格。首次安装要能访问软件源，首次运行 Tectonic 可能下载 TeX 资源。中文字体需有宋体／黑体、Noto Serif/Sans CJK SC 或思源宋体／黑体。

```sh
git clone https://github.com/bcefghj/bili-notes.git
cd bili-notes
conda env create -f environments/latex-pdf.yml
conda run -n latex-pdf python scripts/demo.py work/tim-first-build
```

Apple Silicon 固定版本的安装步骤在[运行环境](references/runtime.md)。上面的演示从 TIM 的真实编辑稿、选用的四帧和四条字幕重建 11 页伴读、3 页精简稿及字幕节选，无需访问 B站或下载访谈音频。两个 PDF 在 `work/tim-first-build/tim/output/pdf/`，每一页的 PNG 在旁边的 `review/`。再次运行时选一个新目录，便于对比。[输入材料](demo/tim-inputs.zip) · [实测记录](VALIDATION.md)

## 整理自己的视频

1. **取发言。** 核对视频 BV、CID、时长与发布日期；有完整字幕就直接用。缺字幕才取音频转写，Apple Silicon 可用 `asr-mlx`。已有其他引擎生成的时间段也可导入。
2. **找值得回看的时刻。** 给每章选一个明确的问题和有辨识度的例子。按这些时间取原片静帧，写图注。专业词第一次影响理解时在 PDF 就地说明。
3. **编辑和排版。** 助手根据发言写 `notes.json`，脚本将其排成两份 LaTeX。长访谈可以连续排章，图文按实际内容换页。
4. **交付前走一遍阅读路径。** 编译检查同片时间链接、章首页、截图宽度和页边界。打开逐页预览，实际从目录找回几个案例，再按发布日期与原标题命名。

[逐步制作命令](references/workflow.md) · [输入格式与依赖](references/runtime.md) · [PDF 编辑标准](references/editorial.md) · [技能入口](SKILL.md)

## 运行范围与许可

本地 Codex 可以调用本机命令和读写项目文件。网页助手是否能取字幕、执行脚本、编译 LaTeX，取决于具体宿主。豆包和 WorkBuddy 的完整交付尚未通过验证。[网页助手说明](WEB.md)

ElegantNote 类文件沿用 [LPPL 许可](assets/latex/ElegantNote-License.txt)。案例内原片截图、发言和平台字幕的权利归相应权利人，保留原片署名与链接。仓库其余内容沿用现有许可状态；公开访问本身不授予额外的再许可权。
