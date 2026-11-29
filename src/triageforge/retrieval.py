import json
from pathlib import Path

import numpy as np
import requests

BASE = 'http://localhost:11434'

def embed_texts(texts, model='nomic-embed-text', batch=16):
    # truncate=False is deliberate: an overlong text must fail visibly, not be silently cut
    out = []
    for i in range(0, len(texts), batch):
        r = requests.post(BASE + '/api/embed', timeout=300,
                          json={'model': model, 'input': texts[i:i + batch], 'truncate': False})
        r.raise_for_status()
        out += r.json()['embeddings']
    return np.array(out, dtype='float32')

def _norm(m):
    return m / np.clip(np.linalg.norm(m, axis=1, keepdims=True), 1e-9, None)

class Retriever:
    def __init__(self, vecs, meta, model):
        self.vecs, self.meta, self.model = _norm(vecs), meta, model

    @classmethod
    def load(cls, model, root='data/embeddings'):
        d = Path(root) / model.replace(':', '-')
        return cls(np.load(d / 'vectors.npy'), json.loads((d / 'meta.json').read_text(encoding='utf-8')), model)

    def query(self, text, exclude_ids=(), exclude_groups=(), k=3):
        q = _norm(embed_texts([text], self.model))[0]
        sims = self.vecs @ q                       # cosine similarity (a score, not a probability)
        res = []
        for i in np.argsort(-sims):
            m = self.meta[i]
            if m['alert_id'] in exclude_ids or m['group'] in exclude_groups:
                continue
            res.append(dict(m, sim=float(sims[i])))
            if len(res) == k:
                break
        return res
