"""Shared offline Resource data validation for all three data boundaries."""
from jsonschema import Draft202012Validator
from typed_json import normalize
def validate_data(data,schema,fields):
    Draft202012Validator(schema).validate(data)
    normalize(data)  # enforce mathematical safe integers, not bool coercion
    for k,v in data.items():
        if type(v) is str and len(v.encode("utf-8"))>8192:raise ValueError("string byte size")
    for k,semantic in fields.items():
        if semantic.get("role")=="primary-label" and (type(data.get(k)) is not str or not data[k].strip()):
            raise ValueError("empty primary label")
