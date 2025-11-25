def test_set_user_active(client, sample_team_data):
    client.post("/team/add", json=sample_team_data)

    response = client.post("/users/setIsActive", json={"user_id": "u1", "is_active": False})
    assert response.status_code == 200
    data = response.json()
    assert data["user"]["user_id"] == "u1"
    assert data["user"]["is_active"] == False


def test_set_user_active_not_found(client):
    response = client.post("/users/setIsActive", json={"user_id": "nonexistent", "is_active": False})
    assert response.status_code == 404