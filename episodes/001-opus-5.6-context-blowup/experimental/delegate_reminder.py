#!/usr/bin/env python3
"""实验性 hook：高思考档位下，主会话连续自己查太久时，提醒模型派 subagent。

只给模型加一句提醒，从不拦截工具；出任何错都放行。每个会话最多提醒 3 次。
我们只在一个真实任务里见它触发过一次，那次模型没有照做，所以放在 experimental。

挂在 PreToolUse 上，写法见同目录 README.md。只用标准库。
"""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

EXPLORE = {"Bash", "Read", "Grep", "Glob"}
STEPS = 10                          # 连续自己查这么多次，提醒一次
CONTEXT_LINES = (480_000, 680_000)  # 上下文过了这两条线，各提醒一次


def context_size(transcript):
    """从会话记录末尾取最近一次请求的上下文大小，取不到就当 0。"""
    try:
        with open(transcript, "rb") as f:
            f.seek(0, os.SEEK_END)
            f.seek(max(0, f.tell() - 400_000))
            lines = f.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return 0
    for line in reversed(lines):
        try:
            usage = json.loads(line)["message"]["usage"]
            return sum(usage.get(k) or 0 for k in (
                "input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return 0


def decide(event, state):
    """返回要提醒的话；不需要提醒就返回 None。state 会被就地更新。"""
    if event.get("agent_id"):  # subagent 自己的调用不管
        return None
    if (event.get("effort") or {}).get("level") not in ("xhigh", "max"):
        return None
    tool = event.get("tool_name")
    if tool not in EXPLORE:
        state["run"] = 0
        return None
    state["run"] = state.get("run", 0) + 1
    said = state.setdefault("said", [])
    if state["run"] < STEPS:
        return None
    size = context_size(event.get("transcript_path") or "")
    passed = [n for n in CONTEXT_LINES if size >= n]
    key = str(passed[-1]) if passed else "early"
    if key in said:
        return None
    said.append(key)
    where = f"上下文已经用了约 {size // 1000}k token。" if passed else ""
    return (f"主会话已经连续自己查了 {state['run']} 次，没有派 subagent。{where}"
            "如果还要跨多个文件查找或翻长日志，请派 subagent 去查，只收结论。"
            "已经知道位置的读取、修改和测试照常做。")


def main():
    event = json.load(sys.stdin)
    session = re.sub(r"[^\w-]", "", str(event.get("session_id") or ""))
    if not session:
        return
    path = Path(tempfile.gettempdir()) / f"delegate-reminder-{session}.json"
    try:
        state = json.loads(path.read_text())
    except (OSError, ValueError):
        state = {}
    message = decide(event, state)
    path.write_text(json.dumps(state))
    if message:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "additionalContext": message}}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # 提醒失败不能影响正常工作
    sys.exit(0)
