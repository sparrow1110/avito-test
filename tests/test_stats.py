def test_stats_assignments(client, sample_team_data):
    client.post("/team/add", json=sample_team_data)

    pr1_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1"
    }
    pr2_data = {
        "pull_request_id": "pr-2",
        "pull_request_name": "Fix bug",
        "author_id": "u2"
    }
    client.post("/pullRequest/create", json=pr1_data)
    client.post("/pullRequest/create", json=pr2_data)

    response = client.get("/stats/assignments")
    assert response.status_code == 200
    data = response.json()
    assert "assignments_per_user" in data
    assert len(data["assignments_per_user"]) >= 2