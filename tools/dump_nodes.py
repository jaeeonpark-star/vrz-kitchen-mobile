"""Dump selected ui_tree nodes in full (options, tabs, defaults)."""
import json
import sys

data = json.load(open(sys.argv[1], encoding="utf-8"))
wanted = set(sys.argv[2:])
found = []


def match(node):
    if node.get("bind") in wanted or node.get("id") in wanted:
        return True
    cls = set((node.get("className") or "").split())
    return bool(cls & wanted)


def walk(node):
    if not isinstance(node, dict):
        return
    if match(node):
        found.append(node)
        return
    for child in node.get("children", []) or []:
        walk(child)
    for tab in (node.get("extra") or {}).get("tabs", []) or []:
        pass


walk(data["ui_tree"])
for node in found:
    print(json.dumps(node, ensure_ascii=False, indent=1)[:3500])
    print("-----")
