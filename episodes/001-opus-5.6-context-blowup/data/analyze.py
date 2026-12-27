#!/usr/bin/env python3
"""用 sessions.csv 重算文章里的每个数字。只用标准库。

用法：python3 analyze.py
"""
import csv
import statistics as st
from pathlib import Path

ROWS = [
    {k: (v if k in ("group", "cli_version", "effort") else float(v) if v else None) for k, v in r.items()}
    for r in csv.DictReader((Path(__file__).parent / "sessions.csv").open())
]
ON, OLD, O55 = "opus-5.6_bash-first", "opus-5.6_no-injection", "opus-5.5_bash-first"
OFF = "opus-5.6_bash-first-off"  # 改完以后的那一次 max 实测，只有 1 个会话


def pick(group, effort=None):
    return [r for r in ROWS if r["group"] == group and (effort is None or r["effort"] == effort)]


def med(values):
    values = [v for v in values if v is not None]
    return st.median(values) if values else float("nan")


def show(name, rows):
    calls = sum(r["all_tool_calls"] for r in rows)
    long_rows = [r for r in rows if r["steps"] >= 20]
    print(f"\n{name}（{len(rows)} 个会话）")
    print(f"  Bash 占工具调用      {sum(r['bash'] for r in rows) / calls:.1%}")
    print(f"  Read 中位次数        {med(r['read'] for r in rows):g}，一次没用的会话 {sum(r['read'] == 0 for r in rows)}")
    print(f"  派过 subagent 的会话 {sum(r['agent'] > 0 for r in rows)}，共 {sum(r['agent'] for r in rows):.0f} 次 / {calls:.0f} 次调用")
    print(f"  每步上下文增量中位   {med(r['context_growth'] / r['steps'] for r in long_rows):,.0f} token")
    print(f"  峰值上下文中位       {med(r['peak_context'] for r in rows):,.0f}")
    print(f"  冲过 90 万的会话     {sum(r['peak_context'] >= 9e5 for r in rows)}")
    print(f"  触发自动压缩的会话   {sum(r['compactions'] > 0 for r in rows)}")
    half = [r["minutes_to_500k"] for r in rows if r["minutes_to_500k"]]
    print(f"  步数中位             {med(r['steps'] for r in rows):g}")
    print(f"  每步写出 token 中位  {med(r['output_tokens'] / r['steps'] for r in long_rows):,.0f}")
    print(f"  冲到 50 万的会话     {len(half)} 个，用时中位 {med(half):.0f} 分钟")


show("Opus 5.6 max，有 Bash First", pick(ON, "max"))
show("Opus 5.6 max，没有 Bash First", pick(OLD, "max"))
show("Opus 5.6 全部档位，有 Bash First", pick(ON))
show("Opus 5.5 max，有 Bash First", pick(O55, "max"))
show("Opus 5.6 max，关掉 Bash First 以后的一次实测", pick(OFF, "max"))

print("\n按 effort 看峰值上下文中位（Opus 5.6，有 Bash First）")
for e in ("medium", "high", "xhigh", "max"):
    r = pick(ON, e)
    print(f"  {e:<7}{len(r):>4} 个  {med(x['peak_context'] for x in r):>9,.0f}  压缩过 {sum(x['compactions'] > 0 for x in r)}")

on = pick(ON)
total = sum(r["context_growth"] for r in on)
print("\n上下文是被什么填满的")
for label, key in (("Bash 输出", "grow_bash_results"), ("思考", "grow_thinking"), ("工具入参", "grow_tool_inputs"), ("Read 输出", "grow_read_results")):
    print(f"  {label:<8}{sum(r[key] for r in on) / total:.0%}")

base = [r for r in on if not r["compactions"] and r["steps"] >= 20]
peak = [r["peak_context"] for r in base]
print(f"\n和峰值上下文的相关系数（{len(base)} 个没压缩过、至少 20 步的会话）")
print(f"  主会话步数  {st.correlation([r['steps'] for r in base], peak):.2f}")
print(f"  Bash 占比   {st.correlation([r['bash'] / r['all_tool_calls'] for r in base], peak):.2f}")

one = [r for r in pick(ON, "max") if r["human_prompts"] <= 1]
print(f"\n只发过一句话的 max 会话 {len(one)} 个，跑满 60 分钟的 {sum(r['minutes'] >= 60 for r in one)} 个，跑满 90 分钟的 {sum(r['minutes'] >= 90 for r in one)} 个，中位 {med(r['minutes'] for r in one):.0f} 分钟")

print("\n派过 subagent 的会话比例（另一批会话：人直接对话的，按关键词从 11 月到 12 月的记录里抽）")
with (Path(__file__).parent / "subagent_by_model.csv").open() as f:
    era = [(r["model"], int(r["used_subagent"]), int(r["used_subagent_beyond_review"])) for r in csv.DictReader(f)]
for m in ("opus-5-5", "opus-5-6"):
    v = [u for k, u, _ in era if k == m]
    x = [u for k, _, u in era if k == m]
    print(f"  {m}  {len(v)} 个里 {sum(v)} 个，{sum(v) / len(v):.0%}；去掉复核类的派发，{sum(x) / len(x):.0%}")
