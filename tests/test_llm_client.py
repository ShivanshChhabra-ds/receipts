"""The HTTP client against a fake OpenAI-compatible server (no real model needed)."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from receipts.agent import OpenAICompatLLM


class _Fake(BaseHTTPRequestHandler):
    seen = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        _Fake.seen.append(body)
        msg = {"role": "assistant", "content": "", "tool_calls": [{"id": "c1", "type": "function",
               "function": {"name": "run", "arguments": json.dumps({"command": "ls"})}}]}
        out = json.dumps({"choices": [{"message": msg}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *a):
        pass


def test_tool_call_parsing():
    srv = HTTPServer(("127.0.0.1", 0), _Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        llm = OpenAICompatLLM("tiny", base_url=f"http://127.0.0.1:{srv.server_port}/v1")
        r = llm.chat([{"role": "user", "content": "hi"}])
    finally:
        srv.shutdown()
    assert [(c.name, c.args) for c in r.calls] == [("run", {"command": "ls"})]
    sent = _Fake.seen[-1]
    assert sent["model"] == "tiny" and {t["function"]["name"] for t in sent["tools"]} == {"run", "read_file", "write_file", "finish"}


def test_text_tool_calls_are_parsed():
    from receipts.agent import parse_text_tool_calls
    text = ('I will run the tests.\n```json\n{"name": "run", "arguments": {"command": "python -m pytest -q"}}\n```\n'
            '<tool_call>{"name": "read_file", "arguments": "{\\"path\\": \\"calc.py\\"}"}</tool_call>'
            ' and {"not": "a call"} {"name": "rm_rf", "arguments": {}}')
    calls = parse_text_tool_calls(text)
    assert [(c.name, c.args) for c in calls] == [("run", {"command": "python -m pytest -q"}),
                                                 ("read_file", {"path": "calc.py"})]


def test_trim_keeps_task_and_never_orphans_a_tool_reply():
    from receipts.agent import trim

    msgs = [{"role": "system", "content": "s"}, {"role": "user", "content": "task"}]
    for i in range(10):
        msgs.append({"role": "assistant", "content": "", "tool_calls": [{"id": f"c{i}"}]})
        msgs.append({"role": "tool", "tool_call_id": f"c{i}", "content": "{}"})
    out = trim(msgs, 8)
    assert out[0]["role"] == "system" and out[1]["content"] == "task"
    assert out[2]["role"] != "tool"
    assert len(out) <= 8
    assert trim(msgs[:4], 8) == msgs[:4]
