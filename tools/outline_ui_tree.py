"""Print the declarative PC card UI tree (ui_tree) as an indented outline."""
import json
import sys

data = json.load(open(sys.argv[1], encoding="utf-8"))
SKIP_LAYOUT = {"display", "boxSizing", "flexDirection"}


def short(value, limit=60):
    text = json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value
    return text if len(text) <= limit else text[: limit - 1] + "…"


def walk(node, depth):
    if not isinstance(node, dict):
        return
    parts = [node.get("type", "?")]
    if node.get("className"):
        parts.append("." + node["className"].replace(" ", "."))
    if node.get("id"):
        parts.append("#" + node["id"])
    if node.get("bind"):
        parts.append("bind=" + node["bind"])
    for key in ("text", "label", "title", "placeholder", "value", "default", "min", "max", "step", "unit"):
        if key in node and node[key] not in ("", None):
            parts.append(f"{key}={short(node[key])}")
    if node.get("options"):
        parts.append("opts=" + short(node["options"], 90))
    layout = {k: v for k, v in (node.get("layout") or {}).items() if k not in SKIP_LAYOUT}
    if layout:
        parts.append("layout=" + short(layout, 90))
    extra = {k: v for k, v in node.items() if k not in {
        "type", "className", "id", "bind", "text", "label", "title", "placeholder", "value",
        "default", "min", "max", "step", "unit", "options", "layout", "children"}}
    if extra:
        parts.append("extra=" + short(extra, 90))
    print("  " * depth + " ".join(parts))
    for child in node.get("children", []) or []:
        walk(child, depth + 1)


walk(data["ui_tree"], 0)
