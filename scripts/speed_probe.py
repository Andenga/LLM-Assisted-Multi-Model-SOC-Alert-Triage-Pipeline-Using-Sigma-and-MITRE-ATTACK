import csv
import statistics
from pathlib import Path

import yaml

from triageforge.manifest import loaded_memory, unload
from triageforge.providers.ollama import call_local, settings_for

SYSTEM = Path("prompts/v1_guarded.txt").read_text(encoding="utf-8")
USER = (
    "<alert_data>\nRule: Suspicious PowerShell Command (level: medium)\n"
    "ATT&CK: T1059.001 Command and Scripting Interpreter: PowerShell (tactic: execution)\n"
    "Asset criticality: medium\nImage: C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe\n"
    "CommandLine: powershell.exe -NoProfile -EncodedCommand RwBlAHQALQBEAGEAdABlAA==\n"
    "ParentImage: C:/Windows/explorer.exe\n</alert_data>"
)

with open("config/models.yaml", encoding="utf-8") as f:
    models = yaml.safe_load(f)["models"]

rows = []
for m in models:
    if not m.get("enabled"):
        continue
    name = m["name"]
    s = settings_for(name)
    unload(name)
    _, cold = call_local(SYSTEM, USER, name, s)
    mem = loaded_memory(name)
    warm = [call_local(SYSTEM, USER, name, s)[1] for _ in range(5)]
    rows.append(
        {
            "model": name,
            "cold_load_s": round(cold["load_seconds"], 2),
            "cold_wall_s": round(cold["wall_seconds"], 2),
            "warm_wall_median_s": round(
                statistics.median(w["wall_seconds"] for w in warm), 2
            ),
            "gen_tok_s_median": round(
                statistics.median(w["generated_tokens_per_second"] or 0 for w in warm), 1
            ),
            "prompt_tok_s_median": round(
                statistics.median(w["prompt_tokens_per_second"] or 0 for w in warm), 1
            ),
            "gen_tokens_median": statistics.median(w["generated_tokens"] for w in warm),
            "memory_gb": round((mem.get("memory_bytes") or 0) / 2**30, 2),
            "vram_gb": round((mem.get("vram_bytes") or 0) / 2**30, 2),
        }
    )
    print(rows[-1])

with open("eval/model_bench/speed_probe.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
