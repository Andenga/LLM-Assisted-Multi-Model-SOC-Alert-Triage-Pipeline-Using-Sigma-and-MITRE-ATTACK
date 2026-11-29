# Embedding & Retrieval Design

## 1. Embedding Model Specification
* **Model Tag:** `nomic-embed-text:latest`
* **Exact Digest:** `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`
* **Architecture / Parameters:** `nomic-bert` (137M parameters, native context: 2048 tokens)
* **Vector Dimension:** `768`
* **Quantization / Size:** `F16` (`261.6 MB` / `274,302,450` bytes)
* **License:** Apache License 2.0
* **Why This Model:** Selected as a lightweight, fast local embedding model supported natively by Ollama's `/api/embed` endpoint, capable of capturing semantic similarity across command-line arguments and Sigma rule descriptions with minimal memory overhead.

## 2. Text Normalization & Leakage Controls (`text_version: 1`)
* **Embedded Representation:** Built using `build_context(alert, info, enrich_on=False)` so only sanitized alert attributes are vectorized.
* **Included Fields:** Rule title, rule severity level, rule tags, and allowlisted event fields (`Image`, `CommandLine`, `ParentImage`, `ParentCommandLine`, `User`, `TargetFilename`, `TargetObject`, `DestinationIp`, `DestinationPort`, `ScriptBlockText`, `NewProcessName`, `SubjectUserName`).
* **Scrubbed / Excluded Data:** Hostnames are masked to `HOST`, `C:\Users\<name>` paths are masked to `USER`, and `source_file`, `origin`, `group`, `split`, and ground-truth labels are strictly excluded from the vector text and stored separately in `meta.json`.
* **Truncation Policy:** `truncate=False` is enforced in `embed_texts()` so oversized inputs fail visibly rather than being silently cut.