#!/usr/bin/env python3
"""Check field limits of openai-plugin/ and build dist/botfy-network-openai-plugin.zip."""
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "openai-plugin"
OUT = ROOT / "dist" / "botfy-network-openai-plugin.zip"
errors = []


def limit(label, value, maximum):
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{label}: missing")
    elif len(value) > maximum:
        errors.append(f"{label}: {len(value)} > {maximum}")


plugin = json.loads((PKG / "plugin.json").read_text())
mcp = json.loads((PKG / "mcp.json").read_text())
oa = plugin["extensions"]["com.openai"]
ui = oa["interface"]

if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", plugin["name"]) or len(plugin["name"]) > 64:
    errors.append("name: invalid")
if not re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"]):
    errors.append("version: not semver")
limit("description", plugin["description"], 4000)
limit("author.name", plugin["author"]["name"], 120)
if len(plugin.get("keywords", [])) > 25:
    errors.append("keywords: more than 25")

limit("displayName", ui["displayName"], 30)
limit("shortDescription", ui["shortDescription"], 30)
limit("longDescription", ui["longDescription"], 4000)
limit("developerName", ui["developerName"], 80)
for key in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
    limit(key, ui.get(key), 1024)
    if not str(ui.get(key, "")).startswith("https://"):
        errors.append(f"{key}: not https")
prompts = ui["defaultPrompt"]
if len(prompts) > 3 or len(set(prompts)) != len(prompts):
    errors.append("defaultPrompt: more than 3 or duplicated")
for p in prompts:
    limit("defaultPrompt", p, 128)

cases = oa["review"]["test_cases"]
if len(cases["positive"]) != 5 or len(cases["negative"]) != 3:
    errors.append("test_cases: need 5 positive and 3 negative")
for c in cases["positive"]:
    for k in ("description", "prompt", "tools_triggered", "expected_behavior"):
        limit(f"positive.{k}", c.get(k), 4000)
for c in cases["negative"]:
    for k in ("description", "prompt"):
        limit(f"negative.{k}", c.get(k), 4000)
limit("release_notes", oa["publication"]["release_notes"], 4000)
if "demo_recording_url" in oa["review"]:
    errors.append("demo_recording_url must be filled outside this package")

servers = mcp["mcpServers"]
if len(servers) != 1:
    errors.append("mcp.json: exactly one server")
for s in servers.values():
    auth = s["extensions"]["com.openai"]["auth"]
    if s["type"] != "streamable-http" or auth["type"] != "oauth" or auth["client"] != {"mode": "dcr"}:
        errors.append("mcp.json: expected streamable-http, oauth, dcr")
    for u in (s["url"], auth["authorizationUrl"], auth["tokenUrl"], auth["registrationUrl"]):
        if not u.startswith("https://"):
            errors.append(f"mcp.json: not https: {u}")

for rel in (ui["composerIcon"], ui["logo"]):
    icon = PKG / rel
    if not icon.is_file():
        errors.append(f"missing {rel}")
        continue
    head = icon.read_bytes()[:24]
    w, h = int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
    if w != h or w < 48 or icon.stat().st_size > 5 * 1024 * 1024:
        errors.append(f"{rel}: must be square, >= 48px, <= 5 MiB")

blob = (PKG / "plugin.json").read_text() + (PKG / "mcp.json").read_text()
if re.search(r"test_credentials|reviewer_instructions|client_secret|private_key", blob):
    errors.append("package contains credential fields")

if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)

OUT.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(PKG.rglob("*")):
        if f.is_file():
            z.write(f, f.relative_to(PKG))
print(f"ok: {OUT.relative_to(ROOT)}")
