"""Offline structural checks only; no external schema retrieval or runtime claims."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator

root = Path(__file__).resolve().parent
schemas = {}
for kind in ("manifest", "registry"):
    schema = json.loads((root.parent / "schemas" / f"{kind}.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    schemas[kind] = Draft202012Validator(schema)

cases = json.loads((root / "cases.json").read_text())["cases"]
for case in cases:
    expected_schema_valid = case["expected"] == "accept" or case["stage"] != "schema"
    actual = schemas[case["target"]].is_valid(case["document"])
    assert actual == expected_schema_valid, case["name"]
    print(case["name"], "schema accepted" if actual else "schema rejected",
          "(semantic check pending)" if case["stage"] != "schema" else "")
for kind in ("manifest", "registry"):
    schemas[kind].validate(json.loads((root / "valid" / f"{kind}.json").read_text()))
print("Structural checks passed; semantic/runtime checks pending.")
