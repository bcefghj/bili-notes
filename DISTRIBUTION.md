# 分发与发现

| 读者的条件 | 入口 | 如何确认 |
|---|---|---|
| 有 Node.js，在某个项目用 Codex | `npx skills add bcefghj/bili-notes --skill bili-notes --agent codex -y` | 在项目中打开 Codex 的技能选择器，查找 `bili-notes` |
| 习惯告诉 Codex 帮忙安装 | 请 `$skill-installer` 从 GitHub 仓库 `bcefghj/bili-notes` 的根目录 `.` 安装，显式命名为 `bili-notes` | 新会话用 `$bili-notes` 调用 |
| 只想收一个文件 | 下载 [bili-notes.zip](downloads/bili-notes.zip)，解压到项目 `.agents/skills/` | 检查 `.agents/skills/bili-notes/SKILL.md` 与同目录 scripts、assets、demo |
| 想用 GitHub 之外的下载域名 | [jsDelivr 技能包](https://cdn.jsdelivr.net/gh/bcefghj/bili-notes@main/downloads/bili-notes.zip) · [校验值](https://cdn.jsdelivr.net/gh/bcefghj/bili-notes@main/downloads/SHA256SUMS) | 在下载目录执行 `shasum -a 256 -c SHA256SUMS` |
| 想浏览技能目录 | [skills.sh 搜索 bili-notes](https://skills.sh/?q=bili-notes) | 目录由第三方更新；仓库直装可独立工作 |

## 项目共享与固定版本

项目安装只影响当前项目。需要个人级安装，可按 Codex 文档把技能目录放进 `~/.agents/skills/`。用 Git 安装时可以检出具体提交；CDN 链接里的 `@main` 可替换为同一提交 SHA，以固定文件和校验值。已有同名技能时先核对其安装位置与版本。[Codex 本地发现位置](https://developers.openai.com/codex/skills/) · [jsDelivr 的 GitHub 文件分发](https://github.com/jsdelivr/jsdelivr#github)

GitLab、Gitee 或自建 Git 服务可托管相同目录。有自己的仓库时推送同一提交，或使用该平台的仓库导入功能。读者可从镜像克隆到项目的 `.agents/skills/bili-notes`。Git 镜像可独立维护；jsDelivr 从 GitHub 分发文件，skills.sh 提供发现与安装入口。打包后的 ZIP 还能通过团队文件空间直接传递。

## 从已有项目采用的做法

- Anthropic 的技能库给每个技能独立入口，把模板和示例放在需要时可读取的位置。这里的 SKILL.md 只写编辑决策，数据与命令放到 references。[Anthropic Skills](https://github.com/anthropics/skills)
- Vercel 的 CLI 把仓库标识和目标助手写进同一条安装命令。这里把可复制命令放首页，同时提供无需 Node 的 ZIP。[Vercel Skills CLI](https://github.com/vercel-labs/skills)
- 按 Agent Skills 规范保留 name、description、scripts、references 与 assets，所有运行路径都相对于安装位置。案例下载与工作目录分开，减少传递成本。[Agent Skills 格式](https://agentskills.io/specification)
