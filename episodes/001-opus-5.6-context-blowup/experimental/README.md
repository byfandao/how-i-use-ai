# 实验性 Hook：盯住主会话，催它派 subagent

**先把丑话说前头：效果还没证实。**

同样思路的旧版 hook 在一次真实的 `max` 任务里触发过 1 次——模型确实收到了提醒，可最后还是头铁自己干完了。目录里这一版是重写的，过了离线单元测试，还没在真实会话里跑过。

## 它干什么

在 `xhigh` 和 `max` 档位下：

- 主会话连续 **10 次** 自己查资料（中间既没改文件，也没派 `subagent`），就往上下文递一句提醒；
- 上下文冲过 **48 万** 和 **68 万** 时，要是主会话又在连续自己硬查，再各递一次提醒；
- **只提醒、不拦工具**，脚本自己出错也直接放行，绝不卡住你干活。

## 想尝鲜怎么装

把 `delegate_reminder.py` 放到 `~/.claude/hooks/`，再把下面这段并进 `~/.claude/settings.json`：

```json
{
  "hooks": {
    "PreToolUse": [
      { "hooks": [{ "type": "command", "command": "python3 ~/.claude/hooks/delegate_reminder.py", "timeout": 5 }] }
    ]
  }
}
```

跑离线单元测试：`python3 -m unittest test_delegate_reminder`
