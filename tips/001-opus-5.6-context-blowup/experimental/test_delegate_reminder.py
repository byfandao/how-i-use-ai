"""python3 -m unittest test_delegate_reminder"""
import json
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path

import delegate_reminder as d


def event(tool="Bash", level="max", **extra):
    return {"tool_name": tool, "effort": {"level": level}, **extra}


class Decide(unittest.TestCase):
    def run_many(self, n, state=None, **kw):
        state = {} if state is None else state
        return [m for m in (d.decide(event(**kw), state) for _ in range(n)) if m]

    def test_reminds_once_on_the_tenth_step(self):
        self.assertEqual(self.run_many(9), [])
        self.assertEqual(len(self.run_many(30)), 1)

    def test_quiet_for_lower_effort_and_subagents(self):
        self.assertEqual(self.run_many(30, level="high"), [])
        self.assertEqual(self.run_many(30, agent_id="agent-1"), [])

    def test_editing_or_delegating_resets_the_count(self):
        for tool in ("Edit", "Agent"):
            state = {}
            self.run_many(9, state)
            d.decide(event(tool), state)
            self.assertEqual(self.run_many(9, state), [])

    def test_context_lines_remind_once_each(self):
        with tempfile.TemporaryDirectory() as tmp:
            log, state = Path(tmp) / "t.jsonl", {}
            for size, expected in ((100_000, 1), (500_000, 1), (700_000, 1), (900_000, 0)):
                log.write_text(json.dumps({"message": {"usage": {"input_tokens": size}}}) + "\n")
                self.assertEqual(len(self.run_many(12, state, transcript_path=str(log))), expected, size)


class Script(unittest.TestCase):
    def call(self, text):
        return subprocess.run([sys.executable, d.__file__], input=text, capture_output=True, text=True)

    def test_bad_input_never_blocks(self):
        for text in ("", "not json", "[]", "{}"):
            r = self.call(text)
            self.assertEqual((r.returncode, r.stdout), (0, ""), text)

    def test_output_shape(self):
        sid = f"test-{uuid.uuid4()}"
        out = [self.call(json.dumps(event(session_id=sid))).stdout for _ in range(10)]
        (Path(tempfile.gettempdir()) / f"delegate-reminder-{sid}.json").unlink()
        self.assertEqual(out[:9], [""] * 9)
        spec = json.loads(out[9])["hookSpecificOutput"]
        self.assertEqual(spec["hookEventName"], "PreToolUse")
        self.assertNotIn("permissionDecision", spec)


if __name__ == "__main__":
    unittest.main()
