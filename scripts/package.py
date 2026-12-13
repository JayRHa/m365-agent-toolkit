"""Reproduce the official app shapes locally without tenant sign-in or provisioning."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import uuid
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "packages"
PROJECT = "https://github.com/JayRHa/m365-agent-toolkit"
VERSION = "1.0.0"
SCHEMAS = {
    "cowork": "https://developer.microsoft.com/json-schemas/teams/v1.28/MicrosoftTeams.schema.json",
    "cli": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
    "da": "https://developer.microsoft.com/json-schemas/copilot/declarative-agent/v1.9/schema.json",
}
COLORS = {"workday": "#5845BB", "delivery": "#03685D", "builder": "#B34423"}


def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()


def archive(name, files):
    path = OUT / (name + ".zip")
    with zipfile.ZipFile(path, "w") as bundle:
        for filename, payload in sorted(files.items()):
            # Stable timestamps, paths and storage for the published checksums.
            entry = zipfile.ZipInfo(filename, (2026, 12, 13, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            bundle.writestr(entry, payload)
    return hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.name


def app_manifest(group, kind):
    short = group["title"] + (" Agent" if kind == "agent" else " Skills")
    return {
        "$schema": SCHEMAS["cowork"], "manifestVersion": "1.28", "version": VERSION,
        "id": str(uuid.uuid5(uuid.NAMESPACE_URL, PROJECT + "/" + group["id"] + "/" + kind)),
        "developer": {"name": "Jannik Reinhard", "websiteUrl": PROJECT,
                      "privacyUrl": PROJECT + "/blob/main/PRIVACY.md",
                      "termsOfUseUrl": PROJECT + "/blob/main/LICENSE"},
        "name": {"short": short, "full": short + " by Jannik Reinhard"},
        "description": {"short": group["description"],
                        "full": group["description"] + " Review supplied material using " +
                                ", ".join(item["title"] for item in group["skills"]) +
                                ". This package includes no remote connectors."},
        "icons": {"color": "color.png", "outline": "outline.png"}, "accentColor": COLORS[group["id"]],
    }


def build(schema_dir=None):
    OUT.mkdir(exist_ok=True)
    groups = json.loads((ROOT / "collection.json").read_text(encoding="utf-8"))
    hashes, seen = [], set()

    def validated(kind, payload):
        if schema_dir:
            import jsonschema
            schema = json.loads((schema_dir / (kind + "-schema.json")).read_bytes())
            validator = jsonschema.validators.validator_for(schema)
            errors = list(validator(schema).iter_errors(payload))
            if errors:
                raise ValueError(f"{kind} {errors[0].json_path} {errors[0].message}")
        return encode(payload)

    for group in groups:
        key = group["id"]
        icons = {name + ".png": (ROOT / "assets" / f"{key}-{size}.png").read_bytes()
                 for name, size in (("color", 192), ("outline", 32))}
        entries, folders, instructions = {}, [], []
        for skill in group["skills"]:
            slug = skill["id"]
            if slug in seen or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
                raise ValueError("Invalid or repeated skill")
            seen.add(slug)
            folder = "skills/" + slug
            path = folder + "/SKILL.md"
            body = (ROOT / path).read_bytes()
            if body.splitlines()[1].decode() != "name: " + slug:
                raise ValueError("Name does not match directory")
            entries[path] = body
            folders.append({"folder": "./" + folder})
            instructions.append(body.decode().split("---", 2)[2].split("## Worked case")[0].strip())
        plugin = app_manifest(group, "skills")
        plugin["agentSkills"] = folders
        hashes.append(archive(key + "-cowork", {**icons, **entries, "manifest.json": validated("cowork", plugin)}))
        cli = {"$schema": SCHEMAS["cli"], "name": "jr-" + key, "version": VERSION,
               "author": {"name": "Jannik Reinhard"}, "license": "MIT", "homepage": PROJECT,
               "description": group["description"]}
        hashes.append(archive(key + "-cli", {**entries, "plugin.json": validated("cli", cli),
                                             "LICENSE": (ROOT / "LICENSE").read_bytes()}))
        agent = app_manifest(group, "agent")
        agent["copilotAgents"] = {"declarativeAgents": [{"id": key, "file": "agent.json"}]}
        guide = "Choose the relevant procedure for the user’s request. Ask for the minimum missing evidence.\n\n"
        spec = {"$schema": SCHEMAS["da"], "version": "v1.9", "name": agent["name"]["short"],
                "description": agent["description"]["full"], "instructions": guide + "\n\n".join(instructions),
                "conversation_starters": [{"text": x["prompt"]} for x in group["skills"]]}
        if len(spec["instructions"]) > 8000:
            raise ValueError("Instructions too long")
        hashes.append(archive(key + "-agent", {**icons, "manifest.json": validated("cowork", agent),
                                               "agent.json": validated("da", spec)}))
    if seen != {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}:
        raise ValueError("Unregistered skill on disk")
    (OUT / "SHA256SUMS").write_text("\n".join(sorted(hashes)) + "\n", encoding="utf-8")
    print(f"Built {len(hashes)} packages from {len(seen)} skills")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schemas", type=Path, help="Local directory with Microsoft and Agent Plugins schemas")
    build(parser.parse_args().schemas)
