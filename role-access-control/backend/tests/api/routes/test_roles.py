import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app import crud
from app.core.config import settings
from app.core.permissions import Role
from app.models import Item, User, UserCreate
from tests.utils.user import user_authentication_headers
from tests.utils.utils import random_email, random_lower_string

API = settings.API_V1_STR


def make_user(
    client: TestClient, db: Session, role: Role
) -> tuple[User, dict[str, str]]:
    """Create a user with the given role and return it with its token headers."""
    email = random_email()
    password = random_lower_string()
    user = crud.create_user(
        session=db, user_create=UserCreate(email=email, password=password, role=role)
    )
    headers = user_authentication_headers(client=client, email=email, password=password)
    return user, headers


def make_item(db: Session, owner: User) -> Item:
    item = Item(title="someone else's item", owner_id=owner.id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


# Expected status per role: (admin, manager, member)
MATRIX = [
    ("GET /users/", (200, 200, 403)),
    ("GET /users/{other}", (200, 200, 403)),
    ("POST /users/", (200, 403, 403)),
    ("PATCH /users/{other}", (200, 403, 403)),
    ("PATCH /users/{other} role", (200, 403, 403)),
    ("PATCH /users/{other} is_active", (200, 403, 403)),
    ("DELETE /users/{other}", (200, 403, 403)),
    ("GET /metrics/", (200, 200, 403)),
    ("GET /items/{other's item}", (200, 403, 403)),
]
ROLES = [Role.admin, Role.manager, Role.member]


@pytest.mark.parametrize("role_index,role", list(enumerate(ROLES)))
@pytest.mark.parametrize("action,expected", MATRIX)
def test_role_endpoint_matrix(
    client: TestClient,
    db: Session,
    role_index: int,
    role: Role,
    action: str,
    expected: tuple[int, int, int],
) -> None:
    _, headers = make_user(client, db, role)
    other, _ = make_user(client, db, Role.member)

    if action == "GET /users/":
        r = client.get(f"{API}/users/", headers=headers)
    elif action == "GET /users/{other}":
        r = client.get(f"{API}/users/{other.id}", headers=headers)
    elif action == "POST /users/":
        body = {"email": random_email(), "password": random_lower_string()}
        r = client.post(f"{API}/users/", headers=headers, json=body)
    elif action == "PATCH /users/{other}":
        r = client.patch(
            f"{API}/users/{other.id}", headers=headers, json={"full_name": "x"}
        )
    elif action == "PATCH /users/{other} role":
        r = client.patch(
            f"{API}/users/{other.id}", headers=headers, json={"role": "manager"}
        )
    elif action == "PATCH /users/{other} is_active":
        r = client.patch(
            f"{API}/users/{other.id}", headers=headers, json={"is_active": False}
        )
    elif action == "DELETE /users/{other}":
        r = client.delete(f"{API}/users/{other.id}", headers=headers)
    elif action == "GET /metrics/":
        r = client.get(f"{API}/metrics/", headers=headers)
    elif action == "GET /items/{other's item}":
        item = make_item(db, other)
        r = client.get(f"{API}/items/{item.id}", headers=headers)
    else:
        raise AssertionError(action)

    assert r.status_code == expected[role_index], r.text


def test_admin_can_set_role(client: TestClient, db: Session) -> None:
    _, admin_headers = make_user(client, db, Role.admin)
    other, _ = make_user(client, db, Role.member)

    r = client.patch(
        f"{API}/users/{other.id}", headers=admin_headers, json={"role": "manager"}
    )
    assert r.status_code == 200
    assert r.json()["role"] == "manager"
    assert set(r.json()["permissions"]) == {"users:read", "metrics:read"}

    r = client.patch(
        f"{API}/users/{other.id}", headers=admin_headers, json={"role": "owner"}
    )
    assert r.status_code == 422


def test_metrics_counts(client: TestClient, db: Session) -> None:
    _, headers = make_user(client, db, Role.manager)
    r = client.get(f"{API}/metrics/", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert set(data["by_role"]) == {"admin", "manager", "member"}
    assert data["by_role"]["manager"] >= 1
    assert data["total"] == data["active"] + data["inactive"]
    assert data["total"] == sum(data["by_role"].values())


def test_demoted_manager_token_loses_access(client: TestClient, db: Session) -> None:
    _, admin_headers = make_user(client, db, Role.admin)
    manager, manager_headers = make_user(client, db, Role.manager)
    assert client.get(f"{API}/users/", headers=manager_headers).status_code == 200

    r = client.patch(
        f"{API}/users/{manager.id}", headers=admin_headers, json={"role": "member"}
    )
    assert r.status_code == 200

    # Same token as before the demotion
    r = client.get(f"{API}/users/", headers=manager_headers)
    assert r.status_code == 403
    assert client.get(f"{API}/users/me", headers=manager_headers).status_code == 200


def test_deactivated_user_token_is_rejected(client: TestClient, db: Session) -> None:
    _, admin_headers = make_user(client, db, Role.admin)
    user, user_headers = make_user(client, db, Role.manager)
    assert client.get(f"{API}/users/me", headers=user_headers).status_code == 200

    r = client.patch(
        f"{API}/users/{user.id}", headers=admin_headers, json={"is_active": False}
    )
    assert r.status_code == 200

    r = client.get(f"{API}/users/me", headers=user_headers)
    assert r.status_code == 401


def test_deleted_user_token_is_rejected(client: TestClient, db: Session) -> None:
    _, admin_headers = make_user(client, db, Role.admin)
    user, user_headers = make_user(client, db, Role.member)
    assert client.get(f"{API}/users/me", headers=user_headers).status_code == 200

    r = client.delete(f"{API}/users/{user.id}", headers=admin_headers)
    assert r.status_code == 200

    r = client.get(f"{API}/users/me", headers=user_headers)
    assert r.status_code == 401


def test_member_cannot_change_own_role(client: TestClient, db: Session) -> None:
    _, headers = make_user(client, db, Role.member)

    r = client.patch(
        f"{API}/users/me", headers=headers, json={"full_name": "x", "role": "admin"}
    )
    assert r.status_code == 200
    assert r.json()["role"] == "member"

    r = client.get(f"{API}/users/me", headers=headers)
    assert r.json()["role"] == "member"
    assert r.json()["permissions"] == []


def test_signup_ignores_role(client: TestClient) -> None:
    body = {
        "email": random_email(),
        "password": random_lower_string(),
        "role": "admin",
    }
    r = client.post(f"{API}/users/signup", json=body)
    assert r.status_code == 200
    assert r.json()["role"] == "member"


def test_admin_cannot_change_own_role_or_active(
    client: TestClient, db: Session
) -> None:
    admin, headers = make_user(client, db, Role.admin)

    r = client.patch(
        f"{API}/users/{admin.id}", headers=headers, json={"role": "member"}
    )
    assert r.status_code == 403
    r = client.patch(
        f"{API}/users/{admin.id}", headers=headers, json={"is_active": False}
    )
    assert r.status_code == 403

    # Other fields of their own account can still be edited
    r = client.patch(
        f"{API}/users/{admin.id}",
        headers=headers,
        json={"full_name": "Still Admin", "role": "admin", "is_active": True},
    )
    assert r.status_code == 200
    assert r.json()["role"] == "admin"
    assert r.json()["is_active"] is True


def test_admin_cannot_delete_self(client: TestClient, db: Session) -> None:
    admin, headers = make_user(client, db, Role.admin)

    r = client.delete(f"{API}/users/{admin.id}", headers=headers)
    assert r.status_code == 403
    r = client.delete(f"{API}/users/me", headers=headers)
    assert r.status_code == 403

    assert client.get(f"{API}/users/me", headers=headers).status_code == 200


@pytest.mark.parametrize("field", ["role", "is_active"])
def test_admin_update_rejects_null_for_required_field(
    client: TestClient, db: Session, field: str
) -> None:
    _, admin_headers = make_user(client, db, Role.admin)
    other, _ = make_user(client, db, Role.member)

    r = client.patch(
        f"{API}/users/{other.id}", headers=admin_headers, json={field: None}
    )
    assert r.status_code == 422

    r = client.get(f"{API}/users/{other.id}", headers=admin_headers)
    assert r.json()["role"] == "member"
    assert r.json()["is_active"] is True
