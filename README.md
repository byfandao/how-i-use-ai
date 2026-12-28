# how-i-use-ai

**别自己啃长文了。**

把这个仓库直接丢给你的 Claude Code 或 Codex，让它先只读查一遍你电脑上最近 14 天的真实会话——中没中招、数据长什么样、该改哪儿，查完用大白话报给你，你点头它才动手。

一集只拆一个坑，全是我们每天重度用 AI 实打实踩出来的：出了什么毛病、抓包和统计数字是多少、怎么查、怎么治。

*Drop this repo link into Claude Code or Codex. Your agent reads the episode, runs a read-only check on your local sessions, and explains what to fix in plain language—touching nothing until you approve.*

## 复制这段，直接甩给你的 AI

Claude Code、Codex，或者任何能读你本地文件的 AI 编程工具都能用：

```text
读一下 https://github.com/byfandao/how-i-use-ai 里的 AGENTS.md，按步骤检查我本机最近 14 天的 AI 会话。
先只读不改：用大白话告诉我中没中招、真实数据是多少。要改哪里、怎么撤回，等我点头再动手。
```

## 目录

| 集 | 踩坑问题 | 你的 AI 会帮你查什么 | 核对到 |
|---|---|---|---|
| 1 | [Opus 5.6 干活干到失忆（附解决方案）](episodes/001-opus-5.6-context-blowup/) | 有没有被暗塞 `Bash First`（`bypass` 和 `auto` 模式都会中招）、派过几次 `subagent`、上下文冲到多高、自动压缩失忆过几次 | Claude Code 2.1.358 |

## 这个仓库的三条规矩

- **真数据配重算脚本**：数字全来自我们自己电脑上的真实会话，脱敏数据和重算脚本都在仓库里。不用光听我说，让你的 AI 当场算一遍。
- **没证实的绝不往定论里掺水**：单次实测、个人习惯、还没跑通的实验性方案，文里全部单列出来说清楚。
- **标死核对版本号**：AI 工具几天一变，每集都会写清核对到哪个版本。新版变了，欢迎直接提 issue。

## 联系饭导

要是帮你省下了钱和时间，顺手点个 Star，更下一集时不迷路。

找饭导，或者约付费的企业 AI 培训（目标就一个：让你的企业提速 100 倍）：

- 个人站：[fandao.dev](https://fandao.dev)
- X：[@byfandao](https://x.com/byfandao)
- 公众号 / 抖音 / 小红书 / 视频号：搜「**饭导**」

*注：仓内文章借 AI 润过色，但抓包取证、拆包核对和本机会话统计全是真人实测核出来的。*

## 致谢

感谢 [LINUX DO](https://linux.do) 社区。

## License

[MIT](LICENSE)
