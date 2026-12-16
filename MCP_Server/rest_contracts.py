"""Argument discovery for REST commands that share the typed Live tool signatures."""
import inspect

from pydantic import ConfigDict, create_model

if __package__:
    from .live_tools import register_live_tools
else:
    from live_tools import register_live_tools


def live_argument_models(commands):
    models = {}

    class CollectSignatures:
        def tool(self, name=None, **metadata):
            def register(function):
                command = name or function.__name__
                if command in commands:
                    fields = {
                        field.name: (
                            field.annotation,
                            ... if field.default is inspect.Parameter.empty else field.default,
                        )
                        for field in inspect.signature(function).parameters.values()
                    }
                    models[command] = create_model(
                        command, __config__=ConfigDict(strict=True, allow_inf_nan=False, extra="allow"), **fields
                    )
                return function
            return register

    register_live_tools(CollectSignatures(), None)
    return models


def describe_arguments(rules):
    types = {str: "string", bool: "boolean", int: "integer", float: "number", list: "array", dict: "object"}
    schema = {"type": "object", "properties": {}, "required": []}
    for name, rule in rules.items():
        field = {"type": types[rule["type"]]}
        for key, target in (("min", "minimum"), ("max", "maximum"), ("allowed_values", "enum")):
            if key in rule:
                field[target] = sorted(rule[key]) if key == "allowed_values" else rule[key]
        if "max_length" in rule:
            field["maxItems" if rule["type"] is list else "maxLength"] = rule["max_length"]
        if rule["type"] is dict:
            field = rule["model"].model_json_schema()
        if rule["type"] is list:
            field["items"] = rule["item"].json_schema() if "item" in rule else {}
        schema["properties"][name] = field
        if not rule.get("optional"):
            schema["required"].append(name)
    return schema
