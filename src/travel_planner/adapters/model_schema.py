"""Close the planner's schema subset and validate before domain interpretation."""
import json


def closed(schema):
    result = dict(schema)
    if "enum" in result:
        result.setdefault("type", "string")
    if "items" in result:
        result["items"] = closed(result["items"])
    if "properties" in result:
        fields = {}
        for name, child in result["properties"].items():
            value = closed(child)
            if name not in result.get("required", []):
                action = "remove" if name in ("remove","withdrawn_requirements") else "set"
                # Distinct first keys let constrained decoding select the union branch.
                unchanged = {"state":{"type":"string","enum":["unchanged"]},"value":{"type":"null"}}
                changed = {"value":value,"state":{"type":"string","enum":[action]}}
                value = {"anyOf":[{"type":"object","properties":fields,
                          "required":list(fields),"additionalProperties":False}
                          for fields in (unchanged,changed)]}
            fields[name] = value
        result.update(properties=fields, required=list(fields), additionalProperties=False)
    return result


def validate(node, value):
    if "anyOf" in node:
        for branch in node["anyOf"]:
            try:
                return validate(branch,value)
            except ValueError:
                continue
        raise ValueError("No matching state")
    kind = {dict:"object", list:"array", str:"string", int:"integer", bool:"boolean", type(None):"null"}.get(type(value))
    types = node["type"]
    if kind not in (types if isinstance(types,list) else [types]) or value not in node.get("enum",[value]):
        raise ValueError
    if kind == "object":
        if value.keys() != node["properties"].keys():
            raise ValueError
        for key, field in node["properties"].items():
            validate(field, value[key])
    if kind == "array":
        if len(value) > node.get("maxItems",65536):
            raise ValueError
        for item in value:
            validate(node["items"],item)
    if kind == "string" and not node.get("minLength",0) <= len(value) <= node.get("maxLength",65536):
        raise ValueError
    if kind == "integer" and not node.get("minimum",value) <= value <= node.get("maximum",value):
        raise ValueError


def unpack(value):
    if isinstance(value,list):
        return [unpack(item) for item in value]
    if not isinstance(value,dict):
        return value
    result = {}
    for key, item in value.items():
        if isinstance(item,dict) and item.keys() == {"state","value"}:
            if (item["state"] == "unchanged") != (item["value"] is None):
                raise ValueError
            if item["state"] == "unchanged":
                continue
            item = item["value"]
        result[key] = unpack(item)
    return result


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError
    return obj


def decode(schema, raw):
    data = json.loads(raw,object_pairs_hook=unique)
    validate(schema,data)
    return unpack(data)
