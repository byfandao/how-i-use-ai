# 自查提示词

复制下面整段，发给你的 Claude Code（别的 AI 编程工具也行，只要它能读你本机的文件）。

````text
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
````
