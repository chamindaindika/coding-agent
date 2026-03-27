from app.skills.skill_registry import SkillRegistry
import inspect

def build_parameters_schema(func):
    sig = inspect.signature(func)

    properties = {}
    required = []

    for name, param in sig.parameters.items():
        # skip self
        if name == "self":
            continue

        # default type = string (you can improve later)
        param_type = "string"

        properties[name] = {
            "type": param_type
        }

        # required if no default value
        if param.default == inspect.Parameter.empty:
            required.append(name)

    return {
        "type": "object",
        "properties": properties,
        "required": required
    }

def get_tools_definitions(registry: SkillRegistry):
    tools = []

    for name, func in registry.skills.items():
        schema = build_parameters_schema(func)

        tools.append({
            "type": "function",
            "function": {
                "name": name,
                "description": func.__doc__ or f"Execute {name}",
                "parameters": schema
            }
        })

    return tools