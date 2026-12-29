"""Offer one tool to Claude Code and pass its commands to the runner.

Claude Code starts this program and speaks MCP with it over standard input and output. It holds no
access of its own. It sends each command to the runner's socket, and the runner alone decides what
happens to it.
"""
import json
import socket
import sys

TOOL = dict(name="run", description=(
    "Run a command with sh in /work and return its exit code and output. Each call starts a new shell, "
    "so a changed directory or variable does not carry over, but files do. Processes left running are "
    "stopped when the command ends. Long output is cut after 20,000 bytes."),
    inputSchema=dict(type="object", properties=dict(command=dict(type="string")), required=["command"],
                     additionalProperties=False))


def ask(path, given):
    """Send one call to the runner and return its answer."""
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as line:
        line.connect(path)
        line.sendall(json.dumps(given).encode() + b"\n")
        with line.makefile("rb") as answer:
            return json.loads(answer.readline())


def reply(message, path):
    method, params = message.get("method"), message.get("params") or {}
    if method == "initialize":
        return dict(result=dict(protocolVersion=params.get("protocolVersion", "2025-06-18"),
                                capabilities=dict(tools={}), serverInfo=dict(name="box", version="1")))
    if method == "tools/list":
        return dict(result=dict(tools=[TOOL]))
    if method == "ping":
        return dict(result={})
    if method == "tools/call" and params.get("name") == TOOL["name"]:
        try:
            text, failed = ask(path, params.get("arguments"))
        except (OSError, ValueError):
            text, failed = "The container is gone.", True
        return dict(result=dict(content=[dict(type="text", text=text)], isError=failed))
    return dict(error=dict(code=-32601, message="Not supported"))


def main():
    for line in sys.stdin:
        message = json.loads(line)
        if "id" in message and "method" in message:
            print(json.dumps(dict(jsonrpc="2.0", id=message["id"], **reply(message, sys.argv[1]))), flush=True)


if __name__ == "__main__":
    main()
