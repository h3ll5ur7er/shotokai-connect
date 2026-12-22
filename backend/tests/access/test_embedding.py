"""The client of the language model, against a small stand-in server."""

import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import ClassVar

import pytest

from shotokai_connect.access.embedding import DIMENSIONS, HttpEmbedder, NoEmbedder


class StandIn(BaseHTTPRequestHandler):
    """Answers /api/embed like Ollama: one vector per input."""

    requests: ClassVar[list[dict[str, object]]] = []
    size: ClassVar[int] = DIMENSIONS
    status: ClassVar[int] = 200

    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        type(self).requests.append({"path": self.path, **body})
        vectors = [[float(len(text))] + [0.0] * (self.size - 1) for text in body["input"]]
        self.send_response(self.status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"model": body["model"], "embeddings": vectors}).encode())

    def log_message(self, *_: object) -> None:
        pass


@pytest.fixture
def model() -> Iterator[str]:
    StandIn.requests, StandIn.size, StandIn.status = [], DIMENSIONS, 200
    server = HTTPServer(("127.0.0.1", 0), StandIn)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def test_each_text_gets_its_vector_in_order(model: str) -> None:
    vectors = HttpEmbedder(model).embed(["Mae-Geri", "Kata"])

    assert vectors is not None
    assert [vector[0] for vector in vectors] == [8.0, 4.0]
    (request,) = StandIn.requests
    assert (request["path"], request["model"]) == ("/api/embed", "bge-m3")
    assert request["input"] == ["Mae-Geri", "Kata"]


def test_the_model_is_told_to_use_a_few_threads_at_most(model: str) -> None:
    """Left alone it starts one per core of the host and gets in its own way."""
    HttpEmbedder(model).embed(["Mae-Geri"])

    threads = StandIn.requests[0]["options"]["num_thread"]  # type: ignore[index]
    assert 1 <= threads <= 4


def test_many_texts_are_sent_in_batches(model: str) -> None:
    vectors = HttpEmbedder(model + "/").embed([f"Text {n}" for n in range(40)])

    assert vectors is not None
    assert len(vectors) == 40
    assert [len(request["input"]) for request in StandIn.requests] == [8, 8, 8, 8, 8]  # type: ignore[arg-type]


def test_no_texts_need_no_request(model: str) -> None:
    assert HttpEmbedder(model).embed([]) == []
    assert StandIn.requests == []


def test_a_model_that_cannot_be_reached_gives_none_not_an_error() -> None:
    assert HttpEmbedder("http://127.0.0.1:9", timeout=1).embed(["Mae-Geri"]) is None


def test_a_failing_model_gives_none(model: str) -> None:
    StandIn.status = 500

    assert HttpEmbedder(model).embed(["Mae-Geri"]) is None


def test_vectors_of_another_size_are_refused(model: str) -> None:
    """A different model would fill the index with vectors that cannot be compared."""
    StandIn.size = 384

    assert HttpEmbedder(model).embed(["Mae-Geri"]) is None


def test_without_a_model_there_are_no_vectors() -> None:
    assert NoEmbedder().embed(["Mae-Geri"]) is None
