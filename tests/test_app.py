import pytest

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as test_client:
        yield test_client


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200


def test_employee_login_page(client):
    response = client.get("/login")
    assert response.status_code == 200


def test_hr_login_page(client):
    response = client.get("/hr-login")
    assert response.status_code == 200


def test_employee_dashboard_requires_login(client):
    response = client.get("/dashboard")

    assert response.status_code == 302
    assert "/login" in response.location


def test_hr_dashboard_requires_login(client):
    response = client.get("/hr")

    assert response.status_code == 302
    assert "/hr-login" in response.location
