# 第 1 集：给 AI 的操作说明

背景和数据在 [README.md](README.md)。这里只写怎么做。

**一句话：** Opus 5.6 什么活都堆在主会话里自己干，上下文很快就满，自动压缩以后前面查过的东西就丢了。

## 这一集适合谁

- 用 Claude Code，模型是 Opus 5.6。
- 平时开 bypass permissions 或 auto 模式，或者思考档位常开 xhigh、max。
- 核对到 Claude Code 2.1.358。用户的版本更新的话，先看检查结果里问题还在不在，不要直接照抄结论。

## 第一步：只读检查

1. `claude --version`
2. 读 [check.py](check.py) 的代码，确认它只读文件、不联网，再运行 `python3 check.py --days 14`。会话记录不在 `~/.claude/projects` 时，把目录作为参数传进去。
3. 看 `~/.claude/settings.json`、项目里的 `.claude/settings.json` 和 `.claude/settings.local.json`：`env` 里有没有 `CLAUDE_CODE_THRIFTY_SONIC`、`CLAUDE_CODE_SUBAGENT_EFFORT`、`CLAUDE_CODE_EFFORT_LEVEL`。只看这几个字段，不要把文件里的密钥念出来。
4. 看用户级和项目级的 `CLAUDE.md`：有没有写什么时候派 subagent，或者写了不许派。
5. 问用户平时用哪个思考档位，或者让他输入 `/effort` 看一眼。

## 第二步：怎么判断

| 查到什么 | 说明 | 建议 |
|---|---|---|
| 最近的会话「被注入 Bash First」大于 0 | 中招了 | 改动 A |
| 会话经常过 50 万，几乎没派过 subagent | 活都堆在主会话 | 改动 B |
| 常开 xhigh 或 max，又经常满 | 档位开太高 | 改动 C |
| 都没有 | 没有这个问题 | 直接告诉用户不用改 |

**用户问「这段提醒什么时候塞进来的」，** 按这个答。这是在 Claude Code 2.1.358、Opus 5.6 上，断网接本机假服务器，看实际请求得到的：

- 开着 bypass permissions 或 auto，发出第一句话时，程序在后面加一条界面上不显示的系统消息，提醒在这条的末尾。中途才切到这两种模式，就在下一句话时加。
- 同时，Bash 工具说明里「不要用它跑 cat、head、tail、sed、awk、echo」那一条被删掉。subagent 收不到提醒，但它的 Bash 说明也是删过的。
- 同一段对话里不重复加，一直留在上下文里。自动压缩或 `/compact` 之后会再加一次。
- 措辞有软硬两种，由程序决定用哪种。
- 设了 `CLAUDE_CODE_THRIFTY_SONIC=0`，提醒没了，那条说明也回来了。

## 第三步：用户同意以后再改

先把要改的文件各备份一份，文件名带上日期。只合并需要的字段，不要重写整个文件。

**改动 A：关掉 Bash First**

- 改 `~/.claude/settings.json`，在 `env` 里加 `"CLAUDE_CODE_THRIFTY_SONIC": "0"`。
- 影响：bypass 和 auto 模式都不再塞那段提醒，模型会重新用 Read、Edit、Write。必须写成 `"0"`，不写不等于关。
- 撤回：删掉这一行。
- 告诉用户：只做这一项不够，上下文照样可能满。

**改动 B：让它把查资料的活派出去**

- 把 [CLAUDE.snippet.md](CLAUDE.snippet.md) 的内容并进用户的 `CLAUDE.md`。和原来的规则冲突时，先问用户听哪条。
- 在 `env` 里加 `"CLAUDE_CODE_SUBAGENT_EFFORT": "medium"`，subagent 就不跟着主会话开 max（要 2.1.315 或更新的版本）。
- 影响：subagent 会多用一些 token，主会话的上下文涨得慢。小活不要派，派了反而更贵更慢，这也是官方让它少派的原因。
- 撤回：删掉加进去的段落和这一行。
- 告诉用户：写了规则，模型也不一定听。要紧的活，直接在话里说「派 subagent 去查」。

**改动 C：平时用 high**

- 让用户自己输入 `/effort high`。难题用 xhigh，max 留给极少数情况。
- 撤回：再输入一次 `/effort` 选回去。

用户担心「会不会变笨」，可以这样答：A 换的是工具，B 是把查资料分出去，主会话的思考档位都没动。作者改完 A 和 B 用 max 实测过一次，每一步写出的 token 没有变少。C 会让它少想一些，这是用户自己选的。

## 第四步：验证

1. 提醒用户：新开的会话才生效。
2. 新会话跑一阵以后，单独查那个会话文件：`python3 check.py 会话文件.jsonl`，「被注入 Bash First」应该是 0。
3. 过几天再跑一次 `check.py --days 7`，和这次的结果比。

## 还没证实的，不要说成定论

- 用户问「官方是不是对的」：对小任务来说没有问题，见 README「那官方有没有道理」。大任务我们没有做过同一道题的对照实验。
- 「小任务用 Codex，其他都用 Claude Opus」是作者自己的选择，不是测出来的。作者没拿 Sonnet 当过主会话，不要替他推荐。
- 改完能省多少上下文、会不会少想：只有一次 max 实测，不是同一道题的对照实验。旧版 Claude Code 里没有 Bash First 的 21 个会话，每步写出的 token 反而少一半，原因分不清。
- 写进 `CLAUDE.md` 能让它多派多少次 subagent：那次实测里它一次都没派。
- [experimental/](experimental/) 里的 hook：没有证实有效，不要主动推荐安装。
