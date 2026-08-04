import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_public_info_endpoint():
    response = client.get("/public/info")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome stranger! This info is public."}


def test_signup_validation():
    response = client.post("/auth/signup", json={})
    assert response.status_code == 400
    assert response.json() == {"error": "Email and password are required"}


def test_signup_success():
    response = client.post("/auth/signup", json={"email": "test@example.com", "password": "password123"})
    assert response.status_code == 201
    data = response.json()
    assert "user" in data
    assert data["user"]["email"] == "test@example.com"


def test_login_validation():
    response = client.post("/auth/login", json={})
    assert response.status_code == 400
    assert response.json() == {"error": "Email and password are required"}


def test_login_invalid_credentials():
    response = client.post("/auth/login", json={"email": "test@example.com", "password": "wrongpassword"})
    assert response.status_code == 401
    assert response.json() == {"error": "Invalid login credentials"}


def test_login_success():
    response = client.post("/auth/login", json={"email": "test@example.com", "password": "password123"})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "user" in data


def test_protected_profile_unauthorized():
    response = client.get("/protected/profile")
    assert response.status_code == 401
    assert response.json() == {"error": "Access token required"}


def test_protected_profile_invalid_token():
    response = client.get("/protected/profile", headers={"Authorization": "Bearer invalid_token_123"})
    assert response.status_code == 401
    assert response.json() == {"error": "Invalid or expired token"}


def test_protected_profile_success():
    login_res = client.post("/auth/login", json={"email": "user@example.com", "password": "password123"})
    token = login_res.json()["access_token"]

    profile_res = client.get("/protected/profile", headers={"Authorization": f"Bearer {token}"})
    assert profile_res.status_code == 200
    data = profile_res.json()
    assert "user" in data
    assert data["user"]["email"] == "user@example.com"


def test_protected_dashboard_success():
    login_res = client.post("/auth/login", json={"email": "user@example.com", "password": "password123"})
    token = login_res.json()["access_token"]

    dash_res = client.get("/protected/dashboard", headers={"Authorization": f"Bearer {token}"})
    assert dash_res.status_code == 200
    assert dash_res.json()["message"] == "Welcome to your protected dashboard"


def test_logout_success():
    login_res = client.post("/auth/login", json={"email": "user@example.com", "password": "password123"})
    token = login_res.json()["access_token"]

    logout_res = client.post("/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert logout_res.status_code == 204
