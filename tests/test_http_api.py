from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

# Adjust this import to match your actual API module.
from src.api import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_api_health_endpoint(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200


def test_api_search_returns_results(client: TestClient) -> None:
    response = client.get(
        "/search",
        params={"query": "What is LoRA?", "k": 5},
    )

    assert response.status_code == 200
    assert isinstance(response.json(), (dict, list))


def test_api_search_rejects_empty_query(client: TestClient) -> None:
    response = client.get(
        "/search",
        params={"query": "", "k": 5},
    )

    assert response.status_code in (400, 422)


@pytest.mark.parametrize("k", [0, -1])
def test_api_search_rejects_invalid_k(
    client: TestClient,
    k: int,
) -> None:
    response = client.get(
        "/search",
        params={"query": "LoRA", "k": k},
    )

    assert response.status_code in (400, 422)


def test_api_answer_returns_answer(client: TestClient) -> None:
    response = client.get(
        "/answer",
        params={"query": "What is LoRA?", "k": 3},
    )

    assert response.status_code == 200
    assert response.json()


def test_api_unknown_route_returns_404(client: TestClient) -> None:
    response = client.get("/this-route-does-not-exist")

    assert response.status_code == 404