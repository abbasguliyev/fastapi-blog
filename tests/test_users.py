import pytest
from httpx import AsyncClient

async def test_register_success(client: AsyncClient):
    response = await client.post("/users/register", json={
        "first_name": "Jhon",
        "last_name": "Doe",
        "email": "test@example.com",
        "password": "password123"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "password" not in data


async def test_register_with_same_email(client: AsyncClient):
    user1 = await client.post("/users/register", json={
        "first_name": "Jhon",
        "last_name": "Doe",
        "email": "test@example.com",
        "password": "password123"
    })

    user2 = await client.post("/users/register", json={
        "first_name": "Jhon",
        "last_name": "Doe",
        "email": "test@example.com",
        "password": "password123"
    })
    assert user1.status_code == 200
    assert user2.status_code == 400

async def test_login_successfully(client: AsyncClient, registered_user):
    response = await client.post("/users/login", json={
        "email": "test@example.com",
        "password": "password123"
    })
    assert registered_user.status_code == 200
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data

async def test_login_incorrect_password(client: AsyncClient, registered_user):
    response = await client.post("/users/login", json={
        "email": "test@example.com",
        "password": "password1234"
    })
    assert registered_user.status_code == 200
    assert response.status_code == 401

async def test_login_incorrect_email(client: AsyncClient, registered_user):
    response = await client.post("/users/login", json={
        "email": "test1@example.com",
        "password": "password123"
    })
    assert registered_user.status_code == 200
    assert response.status_code == 404

async def test_update_user(client: AsyncClient, registered_user, auth_token):
    data = registered_user.json()
    print(f"{data['id']=}")
    id = data["id"]
    response = await client.put(
        f"/users/{id}", 
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "first_name": "New",
            "last_name": "User"
        }
    )
    data = response.json()
    # assert response.status_code == 200
    # assert data["first_name"] == "New"
    # assert data["last_name"] == "User"