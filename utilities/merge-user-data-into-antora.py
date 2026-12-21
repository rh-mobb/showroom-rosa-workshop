#!/usr/bin/env python3
"""Merge AgnosticD provision-user-data.yaml into a copy of content/antora.yml for local builds."""
from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ANTORA_SRC = REPO_ROOT / "content" / "antora.yml"

ALIASES = {
    "ssh_username": ("bastion_ssh_user_name", "ssh_username"),
    "ssh_password": ("bastion_ssh_password", "ssh_password"),
    "targethost": ("bastion_public_hostname", "targethost"),
    "ssh_command": ("bastion_ssh_command", "ssh_command"),
}

DEFAULTS = {
    "rosa_deploy_hcp": "true",
    "rosa_version_next": "5.0.4",
}


def load_yaml(path: Path) -> dict:
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(path.read_text())
        return data if isinstance(data, dict) else {}
    except ImportError:
        pass
    # Ruby Psych (no extra pip packages)
    proc = subprocess.run(
        ["ruby", "-ryaml", "-rjson", "-e", "print JSON.generate(YAML.load_file(ARGV[0]))", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    data = json.loads(proc.stdout)
    return data if isinstance(data, dict) else {}


def dump_yaml(data: dict, path: Path) -> None:
    try:
        import yaml  # type: ignore

        path.write_text(yaml.safe_dump(data, sort_keys=False, default_flow_style=False))
        return
    except ImportError:
        pass
    proc = subprocess.run(
        ["ruby", "-ryaml", "-rjson", "-e", "puts YAML.dump(JSON.parse(STDIN.read))"],
        input=json.dumps(data),
        check=True,
        capture_output=True,
        text=True,
    )
    path.write_text(proc.stdout)


def build_attributes(user_data: dict) -> dict:
    attrs = {k: "" if v is None else str(v) for k, v in user_data.items()}
    guid = attrs.get("guid", "")
    if guid:
        attrs.setdefault("GUID", guid)
    for target, sources in ALIASES.items():
        if attrs.get(target):
            continue
        for key in sources:
            if attrs.get(key):
                attrs[target] = attrs[key]
                break
    if attrs.get("openshift_cluster_ingress_domain") and not attrs.get("rosa_subdomain_base"):
        domain = attrs["openshift_cluster_ingress_domain"]
        if domain.startswith("apps."):
            attrs["rosa_subdomain_base"] = domain.removeprefix("apps.")
    for key, value in DEFAULTS.items():
        attrs.setdefault(key, value)
    return attrs


def main() -> int:
    if len(sys.argv) != 3:
        sys.stderr.write(f"Usage: {sys.argv[0]} <provision-user-data.yaml> <output-antora.yml>\n")
        return 2
    user_path = Path(sys.argv[1]).expanduser().resolve()
    out_path = Path(sys.argv[2]).resolve()
    if not user_path.is_file():
        sys.stderr.write(f"User data file not found: {user_path}\n")
        return 1
    if not ANTORA_SRC.is_file():
        sys.stderr.write(f"Missing {ANTORA_SRC}\n")
        return 1

    base = load_yaml(ANTORA_SRC)
    merged_attrs = build_attributes(load_yaml(user_path))
    antora = copy.deepcopy(base)
    antora.setdefault("asciidoc", {}).setdefault("attributes", {})
    antora["asciidoc"]["attributes"].update(merged_attrs)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    dump_yaml(antora, out_path)
    print(f"Wrote {out_path} with {len(merged_attrs)} attributes (guid={merged_attrs.get('guid', '')})")
    return 0


if __name__ == "__main__":
    sys.exit(main())