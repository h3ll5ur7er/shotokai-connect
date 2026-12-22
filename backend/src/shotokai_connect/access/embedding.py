"""The language model that turns a text into a vector of its meaning.

It runs as a service of its own: Ollama with the model BAAI/bge-m3 (see compose.yaml).
The search works without it, by spelling alone: every failure here ends in "no
vectors", never in a failed search or a note that cannot be saved.
"""

import json
import logging
import os
import urllib.error
import urllib.request
from collections.abc import Sequence
from itertools import batched

log = logging.getLogger(__name__)

# The model as Ollama names it, and the size of the vectors it answers with.
# Another model means other vectors: the index would have to be filled again.
MODEL = "bge-m3"
DIMENSIONS = 1024
_BATCH = 8

# The model is told how many threads to use. Left alone it starts one per core of
# the host, also where it is allowed fewer, and then needs seconds for what takes
# a tenth of a second. More than a few threads bring nothing for texts this short.
_THREADS = min(4, os.cpu_count() or 1)


class HttpEmbedder:
    def __init__(self, url: str, timeout: float = 10.0) -> None:
        """`timeout` bounds how long a search waits for the model before going on without it."""
        self._url = url.rstrip("/") + "/api/embed"
        self._timeout = timeout

    def embed(self, texts: Sequence[str]) -> list[list[float]] | None:
        """One vector of length one per text, or None if the model cannot be reached."""
        vectors: list[list[float]] = []
        try:
            for batch in batched(texts, _BATCH, strict=False):
                vectors.extend(self._ask(batch))
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as problem:
            log.warning("No vectors from the language model: %s", problem)
            return None
        return vectors

    def _ask(self, texts: Sequence[str]) -> list[list[float]]:
        body = json.dumps(
            {
                "model": MODEL,
                "input": list(texts),
                "truncate": True,
                "options": {"num_thread": _THREADS},
            }
        )
        request = urllib.request.Request(
            self._url, body.encode(), {"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(request, timeout=self._timeout) as response:
            vectors: list[list[float]] = json.load(response)["embeddings"]
        if len(vectors) != len(texts) or any(len(v) != DIMENSIONS for v in vectors):
            raise ValueError("The model answered with vectors of an unexpected shape")
        return vectors


class NoEmbedder:
    """Stands in when no language model is configured: the search compares spelling only."""

    def embed(self, texts: Sequence[str]) -> list[list[float]] | None:
        return None
