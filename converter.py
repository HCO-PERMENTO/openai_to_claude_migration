"""
Converts OpenAI export (conversations.json) to Claude-compatible formats.

OpenAI export structure:
  List of conversations, each with a 'mapping' dict of nodes forming a tree.
  Each node has a 'message' with an 'author' role and 'content' parts.

Output formats:
  - markdown: One .md file per conversation (easy to paste into Claude)
  - json:     One .json file per conversation (Claude API messages format)
"""

import json
from pathlib import Path
from datetime import datetime


ROLE_MAP = {
    "user": "Human",
    "assistant": "Assistant",
    "system": "System",
}


def extract_messages(conversation: dict) -> list[dict]:
    """Walk the node tree and return messages in order."""
    mapping = conversation.get("mapping", {})

    # Find root node (no parent or parent not in mapping)
    root_id = None
    for node_id, node in mapping.items():
        parent = node.get("parent")
        if parent is None or parent not in mapping:
            root_id = node_id
            break

    if root_id is None:
        return []

    messages = []

    def walk(node_id):
        node = mapping.get(node_id)
        if not node:
            return
        msg = node.get("message")
        if msg:
            role = msg.get("author", {}).get("role", "")
            content = msg.get("content", {})
            parts = content.get("parts", [])
            text = "\n".join(p for p in parts if isinstance(p, str)).strip()
            if role in ("user", "assistant") and text:
                messages.append({"role": role, "content": text})
        for child_id in node.get("children", []):
            walk(child_id)

    walk(root_id)
    return messages


def safe_filename(title: str, max_len: int = 60) -> str:
    keep = set(" abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_")
    name = "".join(c if c in keep else "_" for c in title).strip()
    return name[:max_len] or "conversation"


def to_markdown(title: str, messages: list[dict]) -> str:
    lines = [f"# {title}\n"]
    for msg in messages:
        role = ROLE_MAP.get(msg["role"], msg["role"].capitalize())
        lines.append(f"**{role}:**\n{msg['content']}\n")
    return "\n---\n\n".join(lines) if len(lines) > 1 else lines[0]


def to_claude_json(messages: list[dict]) -> list[dict]:
    """Return messages in Claude API format (role: user/assistant)."""
    return [{"role": m["role"], "content": m["content"]} for m in messages]


def convert(input_file: str, output_dir: str, fmt: str = "markdown"):
    input_path = Path(input_file)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    with open(input_path, encoding="utf-8") as f:
        conversations = json.load(f)

    count = 0
    for conv in conversations:
        title = conv.get("title") or "Untitled"
        messages = extract_messages(conv)
        if not messages:
            continue

        filename = safe_filename(title)

        if fmt == "markdown":
            content = to_markdown(title, messages)
            out_file = output_path / f"{filename}.md"
            out_file.write_text(content, encoding="utf-8")
        else:
            content = to_claude_json(messages)
            out_file = output_path / f"{filename}.json"
            out_file.write_text(json.dumps(content, ensure_ascii=False, indent=2), encoding="utf-8")

        count += 1

    return count
