# 第 1 集：给 AI 的操作手册

背景和完整统计数据看 [README.md](README.md)，这里只写怎么查、怎么判、怎么改、怎么守边界。

**核心毛病：** Opus 5.6 默认少派 `subagent`，查资料的脏活全堆在主会话里自己干，上下文很快撑满；一旦触发自动压缩，前面查过的内容当场清空。另外，开了 `bypass permissions` 或 `auto` 模式时，客户端还会偷偷塞一段 `Bash First`。

## 适合谁查

- 用 Claude Code，主力模型是 Opus 5.6。
- 日常开 `bypass permissions` 或 `auto` 模式，或者思考档常挂 `xhigh`、`max`。
- 本集核对到 **Claude Code 2.1.358**。要是用户本机版本更新，先以第一步实测查出来的结果为准，别硬套这里的结论。

## 第一步：只读检查（一个文件都别改）

1. 跑 `claude --version` 看当前版本。
2. 先读一遍 [check.py](check.py) 源码，确认它只读本地文件、不联网、不打印对话正文，再跑 `python3 check.py --days 14`（要是用户的会话不在 `~/.claude/projects`，把实际目录当参数传进去）。
3. 查 `~/.claude/settings.json`、项目级 `.claude/settings.json` 和 `.claude/settings.local.json`：只看 `env` 里有没有 `CLAUDE_CODE_THRIFTY_SONIC`、`CLAUDE_CODE_SUBAGENT_EFFORT`、`CLAUDE_CODE_EFFORT_LEVEL`。**回复里绝不打印、绝不念出文件里的任何密钥或 Token。**
4. 查用户级和项目级 `CLAUDE.md`：看里面写没写什么时候派 `subagent`，或者有没有写禁止派 `subagent`。
5. 问用户平时开什么思考档位，或者请他敲 `/effort` 看一眼当前档位。

## 第二步：怎么判

| 查出来的结果 | 问题出在哪 | 建议改什么 |
|---|---|---|
| 最近会话里「被注入 Bash First」大于 `0` | 中了隐藏指令注入 | 改动 A |
| 会话峰值老过 50 万，还几乎没派过 `subagent` | 脏活全堆在主会话 | 改动 B |
| 常开 `xhigh` 或 `max`，动不动冲高或触发压缩 | 日常档位开太高 | 改动 C |
| 上面三条都没有 | 本机没这毛病 | 直接告诉用户不用改 |

**要是用户追问「`Bash First` 这段隐藏提醒到底哪一步塞进来的」，** 按下面抓包核实过的事实答（基于 Claude Code 2.1.358 + Opus 5.6，断网接本地假服务器抓真实请求测出来的）：

- 开着 `bypass permissions` 或 `auto` 模式发第一句话时，客户端会在消息后面追加一条界面看不见的系统消息，提醒就藏在最末尾；中途才切过去，就在发下一句话时塞进来。
- 同一时刻，Bash 工具说明里原本「别用它跑 `cat`、`head`、`tail`、`sed`、`awk`、`echo`」那条禁令会被删掉。`subagent` 虽然收不到那段提醒，但它的 Bash 工具说明同样是删过禁令的版本。
- 同一段对话里不重复追加，随历史上下文每步重发；触发自动压缩或手动 `/compact` 后，下一步会重新塞一次。
- 措辞分软硬两种，客户端决定发哪一种。
- 配上 `CLAUDE_CODE_THRIFTY_SONIC=0` 后，隐藏提醒消失，Bash 说明里的禁令也会回来。

## 第三步：用户点头再改

改之前，先把要动的文件按日期各备份一份。**只合并要加的字段，绝不覆盖整个配置文件。**

### 改动 A：关掉 `Bash First`

- **怎么做**：在 `~/.claude/settings.json` 的 `env` 里加 `"CLAUDE_CODE_THRIFTY_SONIC": "0"`。
- **有什么影响**：`bypass` 和 `auto` 模式都不会再塞隐藏提醒，模型恢复用 `Read`、`Edit`、`Write`。**必须写成字符串 `"0"`**，空着不写不等于关。
- **怎么撤回**：删掉这一行就行。
- **必说提醒**：明明白白告诉用户，光改这一项不够，不解决主会话自己硬扛大活的问题，上下文照样可能爆。

### 改动 B：让主会话把查资料大活派给 `subagent`

- **做法 1**：把 [CLAUDE.snippet.md](CLAUDE.snippet.md) 并进用户的 `CLAUDE.md`。要是跟他原来的规则打架，先问他听哪条。
- **做法 2**：在 `~/.claude/settings.json` 的 `env` 里加 `"CLAUDE_CODE_SUBAGENT_EFFORT": "medium"`，别让 `subagent` 跟着主会话一起烧 `max`（需要 Claude Code `2.1.315` 或更新版本）。
- **有什么影响**：`subagent` 自己会多烧点 token，但主会话上下文涨得慢。提醒用户小活别派，小活外派反而更贵更慢——这也是官方默认劝退少派的原因。
- **怎么撤回**：删掉并进 `CLAUDE.md` 的那段话，再删掉 `settings.json` 里这一行。
- **必说提醒**：写进 `CLAUDE.md` 模型也不一定次次都听；真碰上要紧的大活，直接提问时顺嘴加一句「派 subagent 去查」。

### 改动 C：日常切回 `high` 档

- **怎么做**：让用户自己在会话里敲 `/effort high`。难题再用 `xhigh`，`max` 留给极少数硬骨头。
- **怎么撤回**：随时再敲 `/effort` 切回原来的档位。

**要是用户怕「改完会不会变笨、想得少」：**
告诉他改动 A 只是换回专用读写工具，改动 B 只是把查资料分出去，主会话自己的思考档位一点没动；作者改完 A 和 B 后开 `max` 实测过一次真实任务，平均每步写出的 token 数没变少。只有改动 C 会主动降思考量，换不换由用户自己定。

## 第四步：改完验一遍

1. 提醒用户：**必须新开会话才生效**。
2. 新会话跑一阵活以后，单查这个会话文件：`python3 check.py 会话文件.jsonl`，看「被注入 Bash First」是不是变成 `0` 了。
3. 用几天后，再跑一遍 `python3 check.py --days 7`，跟今天的结果对一下。

## 第五步：还没证实的地方（绝不能当定论讲）

- **官方默认策略对不对**：对小活没毛病（分析见 `README.md`），但大活我们没做过同一道题的严格对照实验。
- **模型怎么选**：「小活上 Codex，其他全用 Claude Opus」只是作者个人习惯，不是测出来的结论；作者从没拿 Sonnet 当过主会话，别替他推荐 Sonnet。
- **改完到底省多少上下文、会不会少想**：目前只有 1 次 `max` 真实任务实测，不是同题对照。而且旧版 Claude Code 里没有 `Bash First` 的 21 个会话，每步写出的 token 反而少一半，具体原因现在分不清。
- **写进 `CLAUDE.md` 能多派几次 `subagent`**：作者那次改后实测里，模型其实 1 次 `subagent` 都没派。
- **[experimental/](experimental/) 里的 hook**：效果还没证实，**别主动推荐用户装**。
