from http import HTTPStatus


def test_protected_user_route_requires_auth(client):
    response = client.get("/api/v1/users/me")

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_dev_login_sets_cookie_and_allows_me(client):
    login = client.post(
        "/api/v1/auth/dev-login",
        json={"email": "User@Example.com", "name": "Example User"},
    )

    assert login.status_code == HTTPStatus.OK
    assert "access_token" in client.cookies
    assert login.json()["user"]["email"] == "user@example.com"

    me = client.get("/api/v1/users/me")

    assert me.status_code == HTTPStatus.OK
    assert me.json()["email"] == "user@example.com"


def test_logout_clears_cookie(client):
    client.post("/api/v1/auth/dev-login", json={"email": "user@example.com"})

    logout = client.post("/api/v1/auth/logout")

    assert logout.status_code == HTTPStatus.NO_CONTENT
    assert "access_token" not in client.cookies
