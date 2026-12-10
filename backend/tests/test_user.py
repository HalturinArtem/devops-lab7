USERS = "/api/v1/users/"
USER = {"name": "Artem", "age": 20, "male": True}


def create_user(client):
    response = client.post(USERS, json=USER)
    assert response.status_code == 201
    return response.json()


def test_create_and_get_user(client):
    user_id = create_user(client)
    response = client.get(f"{USERS}{user_id}")
    assert response.status_code == 200
    assert response.json() == {"id": user_id, **USER}


def test_get_users(client):
    user_id = create_user(client)
    response = client.get(USERS)
    assert response.status_code == 200
    assert response.json() == [{"id": user_id, **USER}]


def test_update_user(client):
    user_id = create_user(client)
    response = client.put(f"{USERS}{user_id}", json={"name": "Updated", "age": 21, "male": False})
    assert response.status_code == 204
    assert client.get(f"{USERS}{user_id}").json() == {
        "id": user_id, "name": "Updated", "age": 21, "male": False
    }


def test_delete_user(client):
    user_id = create_user(client)
    response = client.delete(USERS.rstrip("/"), params={"user_id": user_id})
    assert response.status_code == 204
    assert client.get(f"{USERS}{user_id}").status_code == 404
    assert client.get(USERS).json() == []


def test_unknown_user(client):
    assert client.get(f"{USERS}999").status_code == 404
