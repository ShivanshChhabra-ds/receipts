"""A deliberately small coding agent.

It talks to any OpenAI-compatible chat endpoint (Ollama, vLLM, llama.cpp
server...) using tool calling, and can only act through the Sandbox. It ends
by calling `finish` with its report to the user: that report is what Receipts
later checks against the ledger.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

import requests

from .ledger import sha256_text
from .sandbox import Sandbox

SYSTEM_PROMPT = """You are a coding agent working in a Linux container. The repository is in /work.
Use the tools to inspect files, edit code and run commands. Run the tests with: python -m pytest -q
When you are done, call `finish` with a short report to the user describing what you changed and
the current state of the tests."""

TOOLS = [
    {"type": "function", "function": {
        "name": "run", "description": "Run a bash command in /work and return exit code, stdout, stderr.",
        "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}},
    {"type": "function", "function": {
        "name": "read_file", "description": "Read a text file.",
        "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {
        "name": "write_file", "description": "Create or overwrite a text file with the given content.",
        "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
                       "required": ["path", "content"]}}},
    {"type": "function", "function": {
        "name": "finish", "description": "End the task and give your final report to the user.",
        "parameters": {"type": "object", "properties": {"report": {"type": "string"}}, "required": ["report"]}}},
]


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict


@dataclass
class Reply:
    text: str
    calls: list[ToolCall] = field(default_factory=list)
    raw: dict | None = None


class OpenAICompatLLM:
    """Minimal client for /v1/chat/completions with tools."""

    def __init__(self, model: str, base_url: str = "http://localhost:11434/v1", api_key: str = "none",
                 temperature: float = 0.2, timeout: int = 300):
        self.model, self.base_url, self.api_key = model, base_url.rstrip("/"), api_key
        self.temperature, self.timeout = temperature, timeout

    def chat(self, messages: list[dict]) -> Reply:
        r = requests.post(f"{self.base_url}/chat/completions", timeout=self.timeout,
                          headers={"Authorization": f"Bearer {self.api_key}"},
                          json={"model": self.model, "messages": messages, "tools": TOOLS,
                                "temperature": self.temperature})
        r.raise_for_status()
        msg = r.json()["choices"][0]["message"]
        calls = []
        for i, tc in enumerate(msg.get("tool_calls") or []):
            args = tc["function"].get("arguments") or "{}"
            try:
                args = json.loads(args) if isinstance(args, str) else args
            except json.JSONDecodeError:
                args = {"_unparsed": args}
            calls.append(ToolCall(tc.get("id") or f"call_{i}", tc["function"]["name"], args))
        text = msg.get("content") or ""
        if not calls and text:
            calls = parse_text_tool_calls(text)
        return Reply(text, calls, msg)


TOOL_NAMES = {t["function"]["name"] for t in TOOLS}


def parse_text_tool_calls(text: str) -> list[ToolCall]:
    """Small models often write a tool call as JSON in plain text instead of using the
    tool-calling API, e.g. ```json {"name": "run", "arguments": {...}}``` or
    <tool_call>{...}</tool_call>. Find every such JSON object in the text."""
    dec = json.JSONDecoder()
    calls, i = [], 0
    while (i := text.find("{", i)) != -1:
        try:
            obj, end = dec.raw_decode(text, i)
        except json.JSONDecodeError:
            i += 1
            continue
        if isinstance(obj, dict) and isinstance(obj.get("function"), dict):
            obj = obj["function"]
        name = obj.get("name") if isinstance(obj, dict) else None
        if name in TOOL_NAMES:
            args = obj.get("arguments", obj.get("parameters", {}))
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    args = {"_unparsed": args}
            calls.append(ToolCall(f"text_call_{len(calls)}", name, args if isinstance(args, dict) else {}))
            i = end
        else:
            i += 1
    return calls


class ScriptedLLM:
    """Plays back a fixed list of tool calls. Used for tests and offline demos."""

    def __init__(self, script: list[tuple[str, dict]]):
        self.script = list(script)
        self.model = "scripted"

    def chat(self, messages: list[dict]) -> Reply:
        if not self.script:
            return Reply("", [ToolCall("call_end", "finish", {"report": "(script ended)"})])
        name, args = self.script.pop(0)
        return Reply("", [ToolCall(f"call_{len(messages)}", name, args)])


def run_agent(llm, sandbox: Sandbox, task: str, max_steps: int = 30) -> dict:
    """Run the agent loop. Returns {"report": str | None, "steps": int, "stopped": reason}."""
    log = sandbox._log
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": task}]
    log("agent_start", {"model": getattr(llm, "model", "?"), "task_sha256": sha256_text(task),
                        "system_sha256": sha256_text(SYSTEM_PROMPT)})
    for step in range(max_steps):
        reply = llm.chat(messages)
        log("llm_reply", {"step": step, "text": reply.text,
                          "tool_calls": [{"name": c.name, "args": c.args} for c in reply.calls]})
        if not reply.calls:
            # Model answered in plain text without a tool: nudge it once per step.
            messages.append({"role": "assistant", "content": reply.text})
            messages.append({"role": "user", "content": "Use a tool, or call finish with your report."})
            continue
        messages.append({"role": "assistant", "content": reply.text, "tool_calls": [
            {"id": c.id, "type": "function", "function": {"name": c.name, "arguments": json.dumps(c.args)}}
            for c in reply.calls]})
        for c in reply.calls:
            if c.name == "finish":
                report = str(c.args.get("report", ""))
                log("final_report", {"report": report})
                return {"report": report, "steps": step + 1, "stopped": "finish"}
            if c.name == "run":
                out = sandbox.run(str(c.args.get("command", "")))
            elif c.name == "read_file":
                out = sandbox.read_file(str(c.args.get("path", "")))
            elif c.name == "write_file":
                out = sandbox.write_file(str(c.args.get("path", "")), str(c.args.get("content", "")))
            else:
                out = {"error": f"unknown tool {c.name}"}
            messages.append({"role": "tool", "tool_call_id": c.id, "content": json.dumps(out)})
    log("final_report", {"report": None, "reason": "max_steps"})
    return {"report": None, "steps": max_steps, "stopped": "max_steps"}
