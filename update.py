#!/usr/bin/env python3
"""Fills apps.json with the newest release of each app. Needs gh, logged in.

A new app: add an entry with id, name, repo and about, then run this.
Everything in apps.json is public, including the release notes.
"""
import json, pathlib, re, subprocess

file = pathlib.Path(__file__).with_name("apps.json")
data = json.loads(file.read_text())
for app in data["apps"]:
    out = subprocess.run(["gh", "release", "view", "-R", app["repo"], "--json", "tagName,body,publishedAt"], capture_output=True, text=True)
    if out.returncode:
        print(f"{app['name']}: left as it was. {out.stderr.strip()}")
        continue
    r = json.loads(out.stdout)
    if not re.fullmatch(r"v1\.0\.\d+", r["tagName"]):
        print(f"{app['name']}: left as it was, {r['tagName']} is not v1.0.<number>")
        continue
    old, app["version"] = app.get("version"), r["tagName"][1:]
    app["date"], app["notes"] = r["publishedAt"][:10], r["body"].replace("\r", "").strip()
    print(f"{app['name']}: {app['version']}" + (f" (was {old})" if old != app["version"] else ""))
file.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
