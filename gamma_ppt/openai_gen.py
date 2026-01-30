import json
import os
from pathlib import Path
from openai import OpenAI
from gamma_ppt.models import DeckSpec

# Load .env file if it exists
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    try:
        from dotenv import load_dotenv
        try:
            load_dotenv(env_path)
        except (PermissionError, OSError):
            # If we can't read .env due to permissions, that's okay
            pass
    except ImportError:
        # Fallback: manually parse .env file
        try:
            with open(env_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key.strip()] = value.strip()
        except (PermissionError, OSError):
            pass  # If we can't read it, that's okay

SYSTEM = """You generate presentation content as 'cards' composed of structured 'blocks'.
Return JSON that matches the provided schema exactly.

Guidelines:
- Prefer short paragraphs + bullets.
- Use a row with 2 columns when comparing, or when a slide has both text and an image.
- Use at most 6–10 cards unless the prompt is tiny.
- Do NOT invent real image URLs. If you want an image, output:
  src: "image_prompt: <description>"
"""


def _fix_schema_for_openai(schema: dict) -> dict:
    """Recursively fix schema for OpenAI's strict mode requirements."""
    if isinstance(schema, dict):
        # Remove default values (not allowed in strict mode with $ref)
        if "default" in schema:
            del schema["default"]
        
        # If it's an object type, ensure additionalProperties and required are set
        if schema.get("type") == "object":
            schema["additionalProperties"] = False
            # Ensure all properties are in required array
            if "properties" in schema:
                if "required" not in schema:
                    schema["required"] = list(schema["properties"].keys())
                else:
                    # Make sure all properties are required
                    all_props = set(schema["properties"].keys())
                    required_props = set(schema.get("required", []))
                    if all_props != required_props:
                        schema["required"] = list(all_props)
        
        # Recursively process all values
        for key, value in schema.items():
            if key == "$defs" and isinstance(value, dict):
                # Process definitions
                for def_name, def_schema in value.items():
                    if isinstance(def_schema, dict):
                        _fix_schema_for_openai(def_schema)
            elif isinstance(value, dict):
                _fix_schema_for_openai(value)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        _fix_schema_for_openai(item)
    elif isinstance(schema, list):
        for item in schema:
            if isinstance(item, dict):
                _fix_schema_for_openai(item)
    return schema


def generate_deck_spec(prompt: str, model: str = "gpt-4o") -> DeckSpec:
    client = OpenAI()
    schema = DeckSpec.model_json_schema()
    
    # Ensure root schema has type
    if "type" not in schema:
        schema["type"] = "object"
    
    # Fix schema for OpenAI's strict mode requirements
    schema = _fix_schema_for_openai(schema)
    
    # Ensure root schema has all required fields
    if "properties" in schema:
        schema["additionalProperties"] = False
        if "required" not in schema:
            schema["required"] = list(schema["properties"].keys())
        else:
            # Make sure all properties are required for strict mode
            all_props = set(schema["properties"].keys())
            required_props = set(schema.get("required", []))
            schema["required"] = list(all_props)

    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Create a deck about:\n{prompt}\nReturn DeckSpec JSON only."},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {"name": "DeckSpec", "schema": schema, "strict": True},
        },
    )

    json_str = resp.choices[0].message.content
    data = json.loads(json_str)
    return DeckSpec.model_validate(data)
