# 实验性 hook：提醒模型派 subagent

**先说效果：没证实。** 同样思路的 hook 在一个真实的 max 任务里触发过一次，模型看到了提醒，还是自己做完了。这里的版本是重写的，通过了离线单元测试，没有在真实会话里跑过。

它做的事：`xhigh` 和 `max` 档位下，主会话连续 10 次自己查东西、中间没有改文件也没有派 subagent，就给模型加一句提醒。上下文过 48 万和 68 万时，如果又在连续自己查，再各提醒一次。它不拦截任何工具，出错就放行。

想试的话，把 `delegate_reminder.py` 放到 `~/.claude/hooks/`，再把下面这段合并进 `~/.claude/settings.json`：

```json
{
  "hooks": {
    "PreToolUse": [
      { "hooks": [{ "type": "command", "command": "python3 ~/.claude/hooks/delegate_reminder.py", "timeout": 5 }] }
    ]
  }
}
```

测试：`python3 -m unittest test_delegate_reminder`
