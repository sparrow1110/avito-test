def test_create_team(client, sample_team_data):
    response = client.post("/team/add", json=sample_team_data)
    assert response.status_code == 201
    data = response.json()
    assert data["team"]["team_name"] == "backend"
    assert len(data["team"]["members"]) == 4

def test_create_team_already_exists(client, sample_team_data):
    client.post("/team/add", json=sample_team_data)
    response = client.post("/team/add", json=sample_team_data)
    assert response.status_code == 400
    assert response.json()["detail"]["error"]["code"] == "TEAM_EXISTS"

def test_get_team(client, sample_team_data):
    client.post("/team/add", json=sample_team_data)
    response = client.get("/team/get?team_name=backend")
    assert response.status_code == 200
    data = response.json()
    assert data["team_name"] == "backend"
    assert len(data["members"]) == 4

def test_get_team_not_found(client):
    response = client.get("/team/get?team_name=nonexistent")
    assert response.status_code == 404
    assert response.json()["detail"]["error"]["code"] == "NOT_FOUND"