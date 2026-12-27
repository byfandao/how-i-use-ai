# 第 1 集：Opus 5.6 干活干到失忆

> 饭导使用 AI 教程。2026-12-27，Claude Code 2.1.358。版本更新后，这里的结论可能会变。

**这篇文章是 AI 代笔，可以先看重点。如果不想看 AI 文章，可以直接跳转到最下面，把整个文章用提示词发给你的 AI。**

Opus 5.6 配上最新的 Claude Code，尤其是开着 bypass permissions 或者 auto 模式的时候，会出现上下文膨胀、任务跑不下去的问题。同样的用法，Opus 5.5 的时候没这么严重。

我们查到两件事：

1. **它越来越不爱派 subagent。** 所有活都堆在主会话里，上下文主要是这么撑爆的。
2. **Claude Code 会悄悄让它优先用 Bash，也就是 Bash First。** 这个该关，但只关它，上下文照样会爆。

改法在后面。改完以后，它照样使劲想，上下文也没爆。

这是「饭导使用 AI 教程」的第 1 集。

## 一句话发出去，一个多小时没动静

用 Opus 5.5 的时候，我们一直这么干：思考档位开到 max，开 bypass permissions，上下文 100 万，一句话交代完，让它自己跑。

换成 Opus 5.6，我们照旧。结果经常是一句话发出去，它自己在里面跑一个多小时。

最夸张的一次是这样：

![一句话，130 分钟，上下文用掉 94%](./images/one-prompt.png)

用了 199 次 Bash，2 次 Read，一次 subagent 都没派。

我们翻了本机 12 月 18 日到 27 日的会话记录。只发过一句话的 max 会话有 56 个，其中 9 个跑了 90 分钟以上。

上下文真满了，它会自动压缩：把前面的内容写成一小段摘要，再接着干。

![自动压缩前后，上下文还剩多少](./images/compaction.png)

带着 Bash First（下面会讲）的 177 个 Opus 5.6 会话里，自动压缩发生了 34 次。压缩前是 97 万到 100 万 token，压缩后只剩 6 千到 2.3 万。前面查过的细节，它就不记得了。

## 同样开 max，Opus 5.5 的时候没这样

我们把 Opus 5.5 时期的会话也翻出来比了一遍。两边都是 max，都有 Bash First，最大的差别是换了模型：

![同样是 max，Opus 5.5 和 Opus 5.6 的上下文对比](./images/opus55-vs-56.png)

5.5 的会话，中位数走 161 步，上下文用到 43 万。5.6 只走 92 步，就到了 62 万。

[官方文档也提醒过](https://platform.claude.com/docs/en/build-with-claude/effort)：同一个档位，5.6 的思考量和 5.5 不一样，要重新测。还有一句，查资料的时候，5.6 有时会比 5.5 读得更多，甚至超出任务需要。

**我们的用法没变，模型变了，原来那套就撑不住了。**

## Bash First 是什么

Claude Code 有专门读文件的 Read，专门改文件的 Edit。

开了 bypass permissions 或者 auto 模式以后，程序会往对话里塞一段你在界面上看不到的提醒，让它能用 Bash 就用 Bash：

![你看到的，和模型实际收到的](./images/hidden-prompt.png)

**对，auto 模式也有。** 8 月就有人在 GitHub 上报了，说的正是 auto 模式（[#87971](https://github.com/anthropics/claude-code/issues/87971)），108 个人点了赞，到现在还没关闭。我们翻了最新的 2.1.358 安装包，两种模式的提醒都在。不敢开 bypass、改用 auto 的人，一样会踩到。

我们自己平时开的是 bypass，下面的数据也都是 bypass 的。auto 这条，是从安装包和 GitHub 的报告里核实的。

Opus 5.6 是从 Claude Code 2.1.354 开始中招的。2.1.353 的安装包里没有给 Opus 5.6 的那个标记，2.1.354 开始有。官方更新日志里，我们没搜到这件事。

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

我们印象里，以前它派得勤多了。翻了记录，确实是这样：

![以前一半的会话会派 subagent，现在六个里才一个](./images/subagent-drop.png)

用 Opus 5.5 的 49 个会话，26 个派过 subagent，超过一半。换成 5.6 以后，90 个里只有 15 个。

**Claude 官方也一直在让它少派。** 我们一个版本一个版本地翻安装包：9 月初，程序里多了一个「减少委派」的开关；到 9 月 19 日的 2.1.278，写给模型看的说明里又多了两句：

> A fresh agent costs more than it looks.（新派一个 agent，比看上去要贵。）

> When in doubt, don't spawn.（拿不准，就别派。）

到了 5.6 为什么派得更少，具体原因我们还不知道。结果倒很清楚：不派 subagent，一个大任务就会把上下文撑爆，然后一遍一遍地压缩。

## 那官方有没有道理

**有，但只对小活有道理。**

[官方给 Opus 5 写的指南](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5#controlling-subagent-spawning)里说过，它比以前的模型更爱派 subagent，连小活也派，花费和时间会成倍地涨。让它少派，应该就是这么来的。

优先用 Bash 也一样。[有人拿 10 个小任务测过 Opus 5.6](https://ytimesy.com/blog/bash-only)：只给它 Bash，照样全做对，成本低了 8%。

可我们的用法是一句话交代完，让它跑一两个小时。这种大活，查回来的东西全堆在主会话里，省下的是小钱，丢掉的是记忆。官方那份指南自己也写了：要翻很多文件的大范围调查，值得派出去。

**所以我们的做法是：小活听官方的，大活派出去。**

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

第一行关 Bash First，bypass 和 auto 都管。`THRIFTY_SONIC` 是它在程序里的名字，要明确写成 `"0"`，不写不等于关。

第二行给 subagent 单独设思考档位。不设的话，它可能跟着主会话一起开 max。

**第二，让它把查资料的活派出去。** 它默认被劝着少派，就得有人告诉它可以派。在 CLAUDE.md 里写上：

```markdown
## 什么时候派 subagent

- 要查 3 个以上文件、跨目录搜索、翻长日志：派 subagent 去查，主会话只收结论、文件路径和行号。
- 几件互不依赖的事：一次派多个 subagent 并行做。
- 只看一两个已知文件，或者只改一处：自己做，不用派。
- 自己查的时候，先找到位置，再只打印需要的那几行。
```

最后一条也很管用。[有个开源项目发现](https://github.com/hafiezul/pi-claude-code/pull/30)，5.6 每一轮读回来的内容大约是 5.5 的 4 倍；给它加上这么一句，两个测试任务的 token 分别少了 47% 和 18%，活照样做完。

派出去能省多少？写这篇文章的时候就有个现成的例子：

![subagent 自己用掉 19.3 万 token，只带回一页结论](./images/subagent.png)

要翻一堆旧文章和配图规范，我们派了一个 subagent。它调了 36 次工具，用掉 19.3 万 token，交回主会话的只有一页结论。要是主会话自己翻，读到的东西就全留在它的上下文里了。

**第三，平时用 high。** 输入 `/effort high`。我自己最高一般开到 xhigh，极少数情况才开 max。官方给 Opus 5.6 的默认档位是 medium，文档里也写了，max 容易想过头。

以前用 Opus 5.5，我一直开 max，没觉得各档有多大差别。现在 max 一下子拉开了：

![Opus 5.5 和 Opus 5.6 各档位的 token 用量和得分](./images/effort.png)

这是[第三方测评 Artificial Analysis](https://artificialanalysis.ai/models/claude-opus-5-6) 的数据。5.5 的 max，用量是 xhigh 的 1.6 倍；5.6 的 max，是 xhigh 的 2.9 倍。得分呢，high 61，xhigh 62，max 65。

**我觉得这是好事。** 档位拉开了，才有得选：平时用 high，又快又省；真碰上难题，再花 max 的钱。

三样改完，要新开会话才生效。

## 改完以后，它会不会想得少了

大家最担心这个：关掉 Bash First、改派 subagent，它会不会偷懒，想得没以前深？

**我们实测，它照样会使劲想。**

还是 Opus 5.6，还是 max，拿一个真实任务跑。它平均每一步写出 6,511 token，思考也算在里面；改之前那 118 个会话，中位数是 4,065。一点没少想。

道理也简单。关 Bash First，换的是读文件、改文件的工具。派 subagent，是把查资料的活分出去。主会话的思考档位，两样都没动。

上下文也没爆。这一次跑了 47 分钟，最高用到 44 万，没有触发压缩，前面查过的东西都还在，文件也写完了。

**还有两点：**

1. **光写进 CLAUDE.md，它不一定听。** 要紧的活，直接在话里说一句「派 subagent 去查」。
2. **只关 Bash First 不够。** 省上下文，主要靠把大活派出去，和别一直开 max。

数据都来自我们自己的机器，任务各不相同，给你做个参考。

## 这一集里有什么

| 文件 | 用途 |
|---|---|
| [AI.md](AI.md) | 给 AI 的操作说明：怎么查、怎么判断、怎么改、怎么撤回 |
| [check.py](check.py) | 自查脚本。只读本机的会话记录，不联网：`python3 check.py` |
| [settings.example.json](settings.example.json) | 要加进 `~/.claude/settings.json` 的字段 |
| [CLAUDE.snippet.md](CLAUDE.snippet.md) | 要加进 `CLAUDE.md` 的规则 |
| [PROMPT.md](PROMPT.md) | 自查提示词 |
| [data/](data/) | 匿名后的会话数据，`python3 data/analyze.py` 能重算文章里的主要统计 |
| [experimental/](experimental/) | 提醒模型派 subagent 的 hook，效果没证实 |

你跑出来的数和我们不一样，欢迎来提 issue。

## TL;DR 太长不看，直接看这里

- **问题：** Opus 5.6 什么活都堆在主会话里自己干，上下文很快就满，一压缩就失忆。开 bypass 和 auto 模式的都要查。
- **改三处：** 关掉 Bash First；告诉它大活派 subagent；平时用 high，别一直开 max。
- **不用自己动手：** 复制下面这段，发给你的 AI，它会帮你查、帮你改。

```text
请帮我看懂一篇文章，再检查我的 Claude Code 有没有同样的问题。

仓库在这里。先读 AGENTS.md，再按里面的步骤做第 1 集：
https://github.com/byfandao/how-i-use-ai
打不开就直接告诉我，不要凭印象编内容。

1. 先只读，不改任何东西。用大白话告诉我：这一集讲了什么，哪些地方作者自己说还没证实。
2. 读一遍 check.py 的代码，确认它不联网、不改文件，再运行它，看我最近 14 天的会话。
3. 告诉我：有没有被塞 Bash First，派过几次 subagent，上下文最高到多少，压缩过几次，现在是什么思考档位。没查到的就说没查到。
4. 给我修改建议，说清楚改哪个文件、有什么影响、怎么撤回，等我同意再动手。没有这个问题，就直接说不用改。
5. 动手前先备份，只加需要的字段，不要覆盖我原来的配置。改完提醒我：新开的会话才生效。
```
