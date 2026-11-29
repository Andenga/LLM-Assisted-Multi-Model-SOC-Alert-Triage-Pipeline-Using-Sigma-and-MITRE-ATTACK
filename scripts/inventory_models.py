import json
import platform
import sys
from datetime import UTC, datetime
from pathlib import Path

import psutil
import yaml

from triageforge.manifest import model_identity, ollama_version, sha256_file

with open("config/models.yaml", encoding="utf-8") as f:
    cfg = yaml.safe_load(f)["models"]

now = datetime.now(UTC)
inv = {
    "captured_at_utc": now.isoformat(),
    "ollama_version": ollama_version(),
    "python": platform.python_version(),
    "platform": platform.platform(),
    "ram_gb": round(psutil.virtual_memory().total / 2**30, 1),
    "prompt_sha256": sha256_file("prompts/v1_guarded.txt"),
    "schema_sha256": sha256_file("config/json_schema_v1.json"),
    "models": [model_identity(m["name"]) for m in cfg if m.get("enabled")],
}
out = Path("eval/model_bench/manifests")
out.mkdir(parents=True, exist_ok=True)
f = out / (now.strftime("%Y%m%dT%H%M%SZ") + "_inventory.json")
f.write_text(json.dumps(inv, indent=2), encoding="utf-8")
if "--lock" in sys.argv:
    lock = {
        "locked_at_utc": now.isoformat(),
        "ollama_version": inv["ollama_version"],
        "models": {m["name"]: m for m in inv["models"]},
    }
    Path("eval/model_bench/locked_models.json").write_text(
        json.dumps(lock, indent=2), encoding="utf-8"
    )
    print("locked", len(inv["models"]), "models")
print(f)
