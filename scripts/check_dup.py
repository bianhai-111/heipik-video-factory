"""Check candidate app names against heipik-studio/registry/used_apps.json."""
import json
import os
import sys

REG_PATH = "${HEIPIK_STUDIO_ROOT:-./heipik-studio}/registry/used_apps.json"
with open(REG_PATH, encoding="utf-8") as f:
    reg = json.load(f)

used = {}
for item in reg["used_apps"]:
    keys = [item["name"].lower()] + [a.lower() for a in item.get("aliases", [])]
    for k in keys:
        used[k.strip()] = item

candidates = sys.argv[1:]
if not candidates:
    print(f"Loaded {len(reg['used_apps'])} blocked apps (min_launch_year={reg['rules']['min_launch_year']}).")
    print("Usage: python3 check_dup.py 'App A' 'App B' ...")
    sys.exit(0)

has_conflict = False
for c in candidates:
    norm = c.strip().lower()
    hit = used.get(norm)
    if not hit:
        for k, v in used.items():
            if norm in k or k in norm:
                hit = v
                break
    if hit:
        has_conflict = True
        print(f"[CONFLICT] '{c}' -> already used in {hit['series']} ep {hit['episode']} ({hit['name']})")
    else:
        print(f"[OK]       '{c}' -> not in blacklist (remember to verify launch_year >= {reg['rules']['min_launch_year']})")

sys.exit(1 if has_conflict else 0)
