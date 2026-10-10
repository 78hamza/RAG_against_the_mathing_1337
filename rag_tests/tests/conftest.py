"""Shared fixtures for the rag_against_the_machine test suite.

Nothing here loads a real model or touches the real corpus: every test works
on tiny temporary files, so the whole suite runs in a few seconds.
"""
import json
import os
from typing import Any

import pytest

SEPS = ["\n\n", "\n", " "]
MAX_CHUNK = 2000


@pytest.fixture
def seps() -> list[str]:
    return list(SEPS)


@pytest.fixture
def md_text() -> str:
    return (
        "# Title\n\nIntro paragraph.\n\n"
        "## LoRA\n\nLoRA serving text.\n\n"
        "```python\n# not a header\nx = 1\n```\n\n"
        "## Last\n\nFinal section without trailing newline"
    )


@pytest.fixture
def py_text() -> str:
    return (
        "import os\nfrom typing import Any\n\n\n"
        "class A:\n    \"\"\"doc\"\"\"\n\n"
        "    def f(self):\n        return 1\n\n"
        "    @property\n    def g(self):\n        return 2\n\n"
        "def top(x):\n    return x\n"
    )


@pytest.fixture
def write(tmp_path):
    def _write(name: str, text: str) -> str:
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        return str(p)
    return _write


@pytest.fixture
def toy_index() -> dict[str, Any]:
    """Three chunks, hand-built so BM25 numbers are predictable."""
    chunks = {
        "a.md::0_10": {"file_path": "a.md", "start": 0, "end": 10,
                       "tokens": ["lora", "serving", "adapter", "lora"]},
        "a.md::10_20": {"file_path": "a.md", "start": 10, "end": 20,
                        "tokens": ["quantization", "fp8", "weights"]},
        "b.md::0_30": {"file_path": "b.md", "start": 0, "end": 30,
                       "tokens": ["lora", "logging", "metrics", "server",
                                  "port", "config", "extra", "words"]},
    }
    postings: dict[str, dict[str, int]] = {}
    stats: dict[str, int] = {}
    for cid, m in chunks.items():
        stats[cid] = len(m["tokens"])
        for t in m["tokens"]:
            postings.setdefault(t, {})
            postings[t][cid] = postings[t].get(cid, 0) + 1
    n = len(chunks)
    return {
        "chunk_meta": {"chunks": chunks},
        "chunk_stats": stats,
        "postings": postings,
        "N": n,
        "avgdl": sum(stats.values()) / n,
    }


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    """A cwd with a tiny corpus at the paths the CLI hardcodes."""
    monkeypatch.chdir(tmp_path)
    corpus = tmp_path / "data/raw/vllm-0.10.1"
    (corpus / "docs").mkdir(parents=True)
    (corpus / "vllm").mkdir(parents=True)
    (corpus / "docs/lora.md").write_text(
        "# LoRA Adapters\n\nServe LoRA adapters with --enable-lora.\n\n"
        "## Dynamic loading\n\nUse the load_lora_adapter endpoint.\n"
    )
    (corpus / "docs/quant.md").write_text(
        "# Quantization\n\nFP8 weights reduce memory usage.\n"
    )
    (corpus / "vllm/lora.py").write_text(
        "import os\n\n\nclass LoRALayerWeights:\n"
        "    def optimize(self):\n        return self\n\n"
        "def create_dummy_lora_weights():\n    return None\n"
    )
    return tmp_path


def dump(path, obj) -> str:
    os.makedirs(os.path.dirname(str(path)) or ".", exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f)
    return str(path)
