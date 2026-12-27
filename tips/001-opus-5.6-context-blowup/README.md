# Opus 5.6 什么活都自己干，干到失忆

> 2026-12-27，Claude Code 2.1.358。版本更新后，这里的结论可能会变。

**这篇文章是 AI 写的，重点先放在这里。**

Opus 5.6 配上最新的 Claude Code，尤其是开着 bypass permissions 的时候，会出现上下文膨胀、任务跑不下去的问题。

我们查到两件事：

1. **它几乎不派 subagent。** 所有活都堆在主会话里，上下文主要是这么撑爆的。
2. **Claude Code 会悄悄让它优先用 Bash，也就是 Bash First。** 这个该关，但只关它，上下文照样会爆。

具体的调研和解决办法在下面，感兴趣可以往下看。文字都是 AI 写的，数据来自我们自己的机器。

不想看，就直接复制文章最底部的提示词，让你的 AI 告诉你这篇讲了什么，你有没有中招，要怎么改。

## 一句话发出去，一个多小时没动静

我们平时用 Opus 5.6，思考档位开到 max，开 bypass permissions，上下文 100 万。

最近经常这样：一句话发出去，它自己在里面跑一个多小时，上下文满了，自动压缩。前面查过的东西，只剩一小段摘要。

我们翻了本机 12 月 18 日到 27 日的会话记录。只发过一句话的 max 会话有 56 个，其中 9 个跑了 90 分钟以上。

最夸张的一个，一句话，130 分钟，上下文冲到 94 万。它用了 199 次 Bash，2 次 Read，一次 subagent 都没派。

带着 Bash First 的 177 个 Opus 5.6 会话里，自动压缩发生了 34 次。压缩前是 97 万到 100 万 token，压缩后只剩 6 千到 2.3 万。

## Bash First 是什么

Claude Code 有专门读文件的 Read，专门改文件的 Edit。

开了 bypass permissions 或者 auto 模式以后，程序会往对话里塞一条你在界面上看不到的提醒，大意是：能用 Bash 做的就用 Bash，读文件用 `cat`、`sed -n`，改文件用 `sed` 和脚本。

我们在官方更新日志里没搜到它。8 月就有人在 GitHub 上报了（[#88041](https://github.com/anthropics/claude-code/issues/88041)）。

Opus 5.6 是从 Claude Code 2.1.354 开始中招的。我们比对了安装包：2.1.353 里没有给 Opus 5.6 的那个标记，2.1.354 开始有，写这篇时最新的 2.1.358 里还在。

它带来的麻烦，GitHub 上有人报得很具体：

- 用 Bash 改过的文件，`/rewind` 恢复不了，还会报成功（[#87575](https://github.com/anthropics/claude-code/issues/87575)，还没关闭）。
- 挂在 Read、Edit、Write 上的 hook 不会触发（[#89251](https://github.com/anthropics/claude-code/issues/89251)，还没关闭）。

## 一开始，我们以为就是它

时间对得上，症状也对得上。我们先关了它，还算出一个很漂亮的数：关掉以后，上下文膨胀慢了 23%。

**重新算了一遍，这个数站不住。** 它把停下来等人的时间也算了进去，还混了不同的思考档位。

只比 max 档，按每一步来算，是这样：

![Bash First 改了读法，没让上下文涨得更快](./images/fig1-bash-first.png)

有 Bash First，它几乎不用 Read 了。可是每走一步，上下文涨得一样多。

没有 Bash First 的那 21 个会话，用的是旧版 Claude Code，同样是 Opus 5.6、max 档。它们的峰值上下文中位数是 70 万，也没有比 62 万低。

还有一个反例。一个会话一次 Bash 都没用，老老实实 Read 了 131 次，不到一个小时，也冲到了 92 万。

## 那到底是谁撑爆的

**是主会话自己干了太多步。**

上下文里装的东西，56% 是 Bash 的输出，18% 是思考，16% 是它自己写的命令和参数，Read 读回来的占 4%。

用 Bash 读，还是用 Read 读，读进来的东西都留在主会话里。它走的步数越多，上下文就越高。

思考档位也有关系。medium 的会话，最高用到 32 万左右；xhigh 和 max 都在 60 万以上：

![xhigh 和 max 吃的上下文最多](./images/fig2-effort.png)

## 它为什么不派 subagent

subagent 有自己的上下文，查完只把结论带回来。翻几十个文件、看长日志，本来就该派出去。

可是这 177 个会话里，170 个从头到尾没派过。工具一共调用了 29,658 次，派 subagent 只有 25 次。

我们在 Claude Code 的安装包里找到了一段话，是写给模型看的 Agent 工具说明：

> A fresh agent costs more than it looks.（新派一个 agent，比看上去要贵。）

> When in doubt, don't spawn.（拿不准，就别派。）

**Claude Code 自己就在劝它少派。**

这段话不是 Opus 5.6 才有的，12 月 9 日发布的 2.1.341 里就有。Opus 5.5 也很少派，65 个会话里只有 8 个派过。

差别在于，几乎都是 max 档，Opus 5.5 每走一步，上下文涨 2,500 token 左右，Opus 5.6 要涨 6,300。一样是自己一个人干，5.6 更快顶到头。

## 怎么改

**第一，关掉 Bash First。** 在 `~/.claude/settings.json` 里加上：

```json
{
  "env": {
    "CLAUDE_CODE_THRIFTY_SONIC": "0",
    "CLAUDE_CODE_SUBAGENT_EFFORT": "medium"
  }
}
```

第一行关 Bash First。`THRIFTY_SONIC` 是它在程序里的名字，要明确写成 `"0"`，不写不等于关。

第二行给 subagent 单独设思考档位。不设的话，它可能跟着主会话一起开 max。

**第二，在 CLAUDE.md 里写清楚什么时候该派。** 它默认被劝着少派，就得有人告诉它可以派：

```markdown
## 什么时候派 subagent

- 要查 3 个以上文件、跨目录搜索、翻长日志：派 subagent 去查，主会话只收结论、文件路径和行号。
- 几件互不依赖的事：一次派多个 subagent 并行做。
- 只看一两个已知文件，或者只改一处：自己做，不用派。
```

**第三，平时别开 max。** 输入 `/effort high`，难题再临时开。Claude Code 给 Opus 5.6 的默认档位是 medium，官方文档也写了，max 容易想过头。

改完要新开会话才生效。

## 改完之后好了吗

**我们只能说，有一次很顺利。**

改完以后，我们拿一个真实任务试了一次，还是 Opus 5.6，还是 max。跑了 47 分钟，上下文最高 44 万，没有压缩，文件也写完了。

但是这一次，它还是没派 subagent。CLAUDE.md 里写了，我们还加了一个脚本，在它连续自己查了 10 次以后提醒它，它也没听。**第二步这次没起作用。**

而且改之前的 118 个 max 会话里，本来就有 31 个没超过 44 万。一次顺利，证明不了什么。

我们还看了 3 个只关了 Bash First 的会话。Bash 仍然占九成以上，其中一个照样冲到了 90 万。

所以目前能确定的是：**只关 Bash First 不够。** 写进 CLAUDE.md、降低思考档位能压下来多少，我们还在记录，有了结果会更新到仓库里。

这些数据都来自我们自己的机器，任务各不相同，不是同一道题的对照实验。没有 Bash First 的那组只有 21 个会话，数量也少。

## 数据和脚本都在这里

| 文件 | 用途 |
|---|---|
| [check.py](check.py) | 自查脚本。只读本机的会话记录，不联网：`python3 check.py` |
| [settings.example.json](settings.example.json) | 要加进 `~/.claude/settings.json` 的字段 |
| [CLAUDE.snippet.md](CLAUDE.snippet.md) | 要加进 `CLAUDE.md` 的规则 |
| [PROMPT.md](PROMPT.md) | 自查提示词 |
| [data/](data/) | 匿名后的 264 个会话，`python3 data/analyze.py` 能重算文章里的统计 |
| [experimental/](experimental/) | 提醒模型派 subagent 的 hook，效果没证实 |

你跑出来的数和我们不一样，欢迎来提 issue。

## 复制这段，让你的 AI 帮你查

```text
请帮我看懂一篇文章，再检查我的 Claude Code 有没有同样的问题。

文章和脚本在这里：
https://github.com/byfandao/how-i-use-claude/tree/main/tips/001-opus-5.6-context-blowup
打不开就直接告诉我，不要凭印象编内容。

第一步，只读，先不要改任何东西：
1. 读 README.md，用大白话告诉我：它讲了什么，结论是什么，哪些地方作者自己说还没证实。
2. 读 check.py 的代码，确认它不联网、不改文件，再运行它，检查我最近 14 天的会话。
3. 查我的 Claude Code 版本、~/.claude/settings.json 里的 env，还有用户级和当前项目的 CLAUDE.md。
4. 告诉我：
   - 有多少会话被注入了 Bash First
   - 用 Opus 的会话里，派过 subagent 的有几个
   - 峰值上下文多高，压缩过几次
   - 我现在的思考档位（effort）
   没查到的就说没查到，不要猜。

第二步，给我修改建议，等我同意再动手。可以考虑这几项：
- settings.json 的 env 里加 "CLAUDE_CODE_THRIFTY_SONIC": "0"，关掉 Bash First
- settings.json 的 env 里加 "CLAUDE_CODE_SUBAGENT_EFFORT": "medium"，给 subagent 单独设档（需要 2.1.315 或更新的版本）
- CLAUDE.md 里写清什么时候该派 subagent，参考 CLAUDE.snippet.md
- 平时用 /effort high，难题再临时开 max
每一项说清：改哪个文件，会影响什么，怎么撤回。
如果我的数据里没有这个问题，就直接说不用改。

第三步，我同意以后：
- 先备份要改的文件
- 只加需要的字段，不要覆盖我原来的配置
- 改完提醒我：新开的会话才生效；过几天再跑一次 check.py，和这次的结果比一比
```
