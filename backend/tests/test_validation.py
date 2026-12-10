def test_invalid_age_type(client):
    response = client.post("/api/v1/users/", json={"name": "Test", "age": "abc", "male": True})
    assert response.status_code == 422


def test_empty_database(client):
    response = client.get("/api/v1/users/")
    assert response.status_code == 200
    assert response.json() == []
