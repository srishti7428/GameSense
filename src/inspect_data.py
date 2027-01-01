import json
import sys
from pathlib import Path

# Lets the terminal print Chinese hero and team names
sys.stdout.reconfigure(encoding="utf-8")

DATA_FILE = Path("data/raw/kpl-bp-studio/data/snapshot.json")


def describe(value, name="root", depth=0):
    """Print the shape of the data without printing all of it."""
    indent = "  " * depth

    if isinstance(value, dict):
        print(f"{indent}{name}: dict with {len(value)} keys")
        if depth < 4:
            # Show only the first 12 keys to keep the output short
            for key in list(value)[:12]:
                describe(value[key], key, depth + 1)

    elif isinstance(value, list):
        print(f"{indent}{name}: list with {len(value)} items")
        if value and depth < 4:
            describe(value[0], "first item", depth + 1)

    else:
        print(f"{indent}{name}: {type(value).__name__} = {str(value)[:40]}")


with open(DATA_FILE, encoding="utf-8") as f:
    data = json.load(f)

describe(data)