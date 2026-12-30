from collections.abc import Generator

import jwt
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.core.auth import get_current_user_id
from app.db.session import get_session
from app.main import app


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    def get_test_session() -> Generator[Session, None, None]:
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    app.dependency_overrides[get_current_user_id] = lambda: "user-a"
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


def test_list_and_item_operations_keep_frontend_contract(
    client: TestClient,
) -> None:
    created_list = client.post("/api/lists", json={"title": "  Groceries  "})
    assert created_list.status_code == 201
    list_data = created_list.json()
    assert list_data["title"] == "Groceries"
    assert list_data["open_items_count"] == 0

    created_item = client.post(
        f"/api/lists/{list_data['id']}/items",
        json={"text": "Milk"},
    )
    assert created_item.status_code == 201
    item_data = created_item.json()

    detail = client.get(f"/api/lists/{list_data['id']}")
    assert detail.status_code == 200
    assert detail.json()["items"][0]["text"] == "Milk"
    assert detail.json()["open_items_count"] == 1

    completed = client.patch(
        f"/api/items/{item_data['id']}",
        json={"is_done": True},
    )
    assert completed.status_code == 200
    assert completed.json()["is_done"] is True


def test_users_cannot_access_other_users_lists_or_items(
    client: TestClient,
) -> None:
    created_list = client.post("/api/lists", json={"title": "Private"})
    list_id = created_list.json()["id"]
    item = client.post(
        f"/api/lists/{list_id}/items",
        json={"text": "Secret"},
    ).json()

    app.dependency_overrides[get_current_user_id] = lambda: "user-b"
    assert client.get(f"/api/lists/{list_id}").status_code == 404
    assert client.patch(
        f"/api/items/{item['id']}",
        json={"is_done": True},
    ).status_code == 404


def test_token_without_key_id_is_rejected_without_trusting_claims() -> None:
    token = jwt.encode(
        {"sub": "forged-user"},
        "test-signing-key-that-is-long-enough-for-hs256",
        algorithm="HS256",
    )
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

    with pytest.raises(HTTPException) as error:
        get_current_user_id(credentials)

    assert error.value.status_code == 401


def test_blank_list_title_is_rejected(client: TestClient) -> None:
    response = client.post("/api/lists", json={"title": "   "})
    assert response.status_code == 422


def test_root_serves_frontend_and_config_endpoint_is_public(
    client: TestClient,
) -> None:
    page = client.get("/")
    assert page.status_code == 200
    assert b"TaskFlow" in page.content
    assert b"cdn.tailwindcss.com" not in page.content
    assert b"unpkg.com" not in page.content

    config = client.get("/api/config")
    assert config.status_code == 200
    assert set(config.json()) == {
        "auth0_domain",
        "auth0_client_id",
        "auth0_api_audience",
    }


def test_frontend_assets_are_served_locally(client: TestClient) -> None:
    stylesheet = client.get("/static/css/app.css")
    auth_sdk = client.get("/static/vendor/auth0-spa-js.production.js")
    icons = client.get("/static/vendor/lucide.min.js")
    avatar = client.get("/static/img/avatar-placeholder.svg")

    assert stylesheet.status_code == 200
    assert auth_sdk.status_code == 200
    assert icons.status_code == 200
    assert avatar.status_code == 200
