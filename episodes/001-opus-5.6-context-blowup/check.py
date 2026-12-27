#!/usr/bin/env python3
"""查一查你的 Claude Code 会话有没有被 Bash First 影响、上下文是怎么涨上去的。

只读本机的会话记录，不联网，不改任何文件，也不打印对话内容。只用标准库，Python 3.8+。

用法：
  python3 check.py                 最近 14 天
  python3 check.py --days 30       最近 30 天
  python3 check.py 某个会话.jsonl   只看指定文件或目录
"""
import argparse
import json
import os
import statistics as st
import time
from collections import Counter
from pathlib import Path


def scan(path):
    tools, models, versions = Counter(), Counter(), Counter()
    seen, tool_ids = set(), set()
    peak = compactions = 0
    bash_first = bypass = False
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if not isinstance(row, dict):
                continue
            if row.get("version"):
                versions[row["version"]] += 1
            kind = row.get("type")
            if kind == "attachment":
                a = row.get("attachment") or {}
                # auto 和 bypass permissions 两种模式都会塞，bypass 字段标明是不是后者
                if a.get("type") == "auto_mode" and a.get("bashFirst") is True:
                    bash_first, bypass = True, bypass or a.get("bypass") is True
            elif kind == "system" and row.get("subtype") == "compact_boundary":
                compactions += 1
            elif kind == "assistant":
                m = row.get("message") or {}
                # 一条回复会拆成多行，每行都带同一份用量，按消息 ID 只算一次
                if m.get("id") not in seen:
                    seen.add(m.get("id"))
                    if m.get("model") and m["model"] != "<synthetic>":
                        models[m["model"]] += 1
                    u = m.get("usage") or {}
                    peak = max(peak, sum(u.get(k) or 0 for k in (
                        "input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")))
                for b in m.get("content") or []:
                    if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("id") not in tool_ids:
                        tool_ids.add(b.get("id"))
                        tools[b.get("name")] += 1
    if not models:
        return None
    return {
        "id": Path(path).stem[:8],
        "model": models.most_common(1)[0][0],
        "version": versions.most_common(1)[0][0] if versions else "?",
        "steps": len(seen), "peak": peak, "compactions": compactions,
        "bash_first": bash_first, "bypass": bypass, "calls": sum(tools.values()),
        "bash": tools["Bash"], "read": tools["Read"], "agent": tools["Agent"] + tools["Task"],
    }


def find(target, days):
    target = Path(target).expanduser()
    if target.is_file():
        return [target]
    since = time.time() - days * 86400
    return [p for p in target.rglob("*.jsonl")
            if "subagents" not in p.parts and p.stat().st_mtime >= since]


def main():
    default = Path(os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude") / "projects"
    ap = argparse.ArgumentParser(description="检查 Claude Code 会话的 Bash First 和上下文情况（只读）")
    ap.add_argument("target", nargs="?", default=str(default))
    ap.add_argument("--days", type=int, default=14)
    args = ap.parse_args()

    files = find(args.target, args.days)
    rows = [r for r in map(scan, files) if r and r["calls"]]
    if not rows:
        print(f"没找到可统计的会话：{args.target}（最近 {args.days} 天，{len(files)} 个文件）")
        return

    for model in sorted({r["model"] for r in rows}):
        g = [r for r in rows if r["model"] == model]
        calls = sum(r["calls"] for r in g)
        print(f"\n{model}：{len(g)} 个会话")
        hit = [r for r in g if r["bash_first"]]
        print(f"  被注入 Bash First      {len(hit)} 个（其中 bypass permissions 模式 {sum(r['bypass'] for r in hit)} 个）")
        print(f"  Bash 占工具调用        {sum(r['bash'] for r in g) / calls:.0%}")
        print(f"  Read 中位次数          {st.median(r['read'] for r in g):g}")
        print(f"  派过 subagent          {sum(r['agent'] > 0 for r in g)} 个")
        print(f"  峰值上下文中位         {st.median(r['peak'] for r in g):,.0f}")
        print(f"  触发过上下文压缩       {sum(r['compactions'] > 0 for r in g)} 个")

    print("\n上下文最高的 5 个会话")
    print("  会话      版本       步数   峰值上下文  Bash  Read  subagent  压缩  Bash First")
    for r in sorted(rows, key=lambda r: -r["peak"])[:5]:
        print(f"  {r['id']}  {r['version']:<9}{r['steps']:>5}  {r['peak']:>10,}  {r['bash']:>4}  {r['read']:>4}"
              f"  {r['agent']:>8}  {r['compactions']:>4}  {'有' if r['bash_first'] else '无'}")


if __name__ == "__main__":
    main()
