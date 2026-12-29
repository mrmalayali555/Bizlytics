"""Generate per-entity JSON Schema files and TypeScript types from openapi.yaml.

Usage: python contracts/tools/generate_artifacts.py
The OpenAPI document is the single source of truth; generated files are committed.
"""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
SPEC_PATH = ROOT / "contracts" / "openapi.yaml"
SCHEMA_DIR = ROOT / "contracts" / "schemas"
TS_PATH = ROOT / "contracts" / "types.ts"
spec = yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))
schemas: dict[str, Any] = spec["components"]["schemas"]
SCHEMA_DIR.mkdir(parents=True, exist_ok=True)


def convert(node: Any) -> Any:
    if isinstance(node, list):
        return [convert(x) for x in node]
    if not isinstance(node, dict):
        return node
    out: dict[str, Any] = {}
    nullable = node.get("nullable", False)
    for key, value in node.items():
        if key == "nullable":
            continue
        if key == "$ref" and isinstance(value, str):
            out[key] = value.replace("#/components/schemas/", "") + ".schema.json"
        elif key == "example":
            out["examples"] = [convert(value)]
        elif key == "examples":
            out["examples"] = [convert(v.get("value", v)) for v in value.values()] if isinstance(value, dict) else convert(value)
        else:
            out[key] = convert(value)
    if nullable and "type" in out and isinstance(out["type"], str):
        out["type"] = [out["type"], "null"]
    elif nullable and "$ref" in out:
        out = {"anyOf": [out, {"type": "null"}]}
    return out


for name, schema in schemas.items():
    doc = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": f"https://business-doctor.local/contracts/schemas/{name}.schema.json",
        "title": name,
        **convert(copy.deepcopy(schema)),
    }
    (SCHEMA_DIR / f"{name}.schema.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

IDENT = re.compile(r"^[A-Za-z_$][A-Za-z0-9_$]*$")


def ts_literal(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


def ts_type(node: dict[str, Any], indent: int = 0) -> str:
    if "$ref" in node:
        return node["$ref"].split("/")[-1]
    if "enum" in node:
        return " | ".join(ts_literal(v) for v in node["enum"])
    if "anyOf" in node:
        return " | ".join(ts_type(x, indent) for x in node["anyOf"])
    if "oneOf" in node:
        return " | ".join(ts_type(x, indent) for x in node["oneOf"])
    t = node.get("type")
    nullable = node.get("nullable", False)
    if isinstance(t, list):
        nullable = nullable or "null" in t
        t = next((x for x in t if x != "null"), None)
    if t == "null":
        return "null"
    if t == "string":
        base = "string"
    elif t in ("integer", "number"):
        base = "number"
    elif t == "boolean":
        base = "boolean"
    elif t == "array":
        item = node.get("items", {})
        base = f"Array<{ts_type(item, indent)}>"
    elif t == "object" or "properties" in node:
        props: dict[str, Any] = node.get("properties", {})
        required = set(node.get("required", []))
        additional = node.get("additionalProperties", False)
        pad = "  " * (indent + 1)
        end = "  " * indent
        lines: list[str] = []
        if not props:
            if isinstance(additional, dict):
                base = f"Record<string, {ts_type(additional, indent)}>"
            elif additional is True:
                base = "Record<string, unknown>"
            else:
                base = "Record<string, never>"
        else:
            lines.append("{")
            for key, val in props.items():
                optional = "" if key in required else "?"
                key_repr = key if IDENT.match(key) else ts_literal(key)
                desc = val.get("description")
                if desc:
                    lines.append(f"{pad}/** {desc.replace('*/', '* /')} */")
                lines.append(f"{pad}{key_repr}{optional}: {ts_type(val, indent + 1)};")
            if additional is True:
                lines.append(f"{pad}[key: string]: unknown;")
            elif isinstance(additional, dict):
                lines.append(f"{pad}[key: string]: {ts_type(additional, indent + 1)};")
            lines.append(f"{end}}}")
            base = "\n".join(lines)
    else:
        base = "unknown"
    if nullable:
        return f"{base} | null"
    return base


type_names = [n for n, s in schemas.items() if "enum" in s]
object_names = [n for n, s in schemas.items() if "enum" not in s]
lines: list[str] = [
    "/* eslint-disable */",
    "/**",
    " * AUTO-GENERATED from contracts/openapi.yaml by contracts/tools/generate_artifacts.py.",
    " * Do not edit by hand. Contract changes require a PR to /contracts and sign-off from both developers.",
    " * Money fields are integer paise; dates are YYYY-MM-DD IST; timestamps are ISO 8601 with +05:30.",
    " */",
    "",
]
for name in type_names:
    lines.append(f"export type {name} = {' | '.join(ts_literal(v) for v in schemas[name]['enum'])};")
    lines.append("")
for name in object_names:
    node = schemas[name]
    if node.get("type") == "object" and not node.get("properties") and "additionalProperties" in node:
        lines.append(f"export type {name} = {ts_type(node)};")
    else:
        lines.append(f"export interface {name} {ts_type(node)}")
    lines.append("")

TS_PATH.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
print(f"Wrote {len(schemas)} JSON schema files and {TS_PATH} ({len(type_names)} enums, {len(object_names)} objects)")
