# how-i-use-claude

我是饭导，卖五常大米的，每天用 Claude Code 干活。

这里放我们用 Claude 踩过的坑：查到了什么，数据是多少，设置改了哪里。每一篇都带一段提示词，你可以直接复制给自己的 AI，让它看看你有没有同样的问题。

*Real problems we hit running Claude Code every day, with the data, the fix, and a prompt your own agent can run. Written in Chinese.*

## 目录

| # | 问题 | 结论 | 最后核对 |
|---|---|---|---|
| 001 | [Opus 5.6 什么活都自己干，干到失忆](tips/001-opus-5.6-context-blowup/) | 它几乎不派 subagent，上下文全堆在主会话里。Bash First 该关，但只关它不够 | Claude Code 2.1.358 |

## 一分钟自查

只读你本机的会话记录，不联网，不改文件：

```bash
git clone https://github.com/byfandao/how-i-use-claude
python3 how-i-use-claude/tips/001-opus-5.6-context-blowup/check.py
```

它会告诉你：多少会话被注入了 Bash First，派过几次 subagent，上下文最高到多少，压缩过几次。

## 这里的规矩

- 没证实的写明没证实。
- 数据能公开的都公开，附上重算的脚本。
- Claude Code 更新很快，每篇都写明核对到哪个版本。过期了欢迎提 issue。

文章大多是 AI 写的，数据来自我们自己的机器。

X：[@byfandao](https://x.com/byfandao)

## License

[MIT](LICENSE)
