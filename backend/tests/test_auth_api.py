from django.contrib.auth import get_user_model


def test_register_endpoint_creates_user(api_client):
    res = api_client.post(
        "/api/auth/register/",
        {"email": "new@example.com", "username": "newuser", "password": "StrongPass123!"},
        format="json",
    )
    assert res.status_code == 201
    assert get_user_model().objects.filter(email="new@example.com").exists()


def test_login_returns_tokens(api_client):
    User = get_user_model()
    User.objects.create_user(email="login@example.com", username="login", password="StrongPass123!")

    res = api_client.post(
        "/api/auth/login/",
        {"email": "login@example.com", "password": "StrongPass123!"},
        format="json",
    )
    assert res.status_code == 200
    assert "access" in res.data
    assert "refresh" in res.data
