def test_get_user_reviews_distributes_to_two_random_reviewers(client, sample_team_data):
    client.post("/team/add", json=sample_team_data)

    pr_data = {
        "pull_request_id": "pr-999",
        "pull_request_name": "Important changes",
        "author_id": "u1",
    }
    response = client.post("/pullRequest/create", json=pr_data)
    assert response.status_code == 201

    active_non_author = [m for m in sample_team_data["members"] if m["is_active"] and m["user_id"] != "u1"]
    reviewers_with_pr = []

    for member in active_non_author:
        user_id = member["user_id"]
        resp = client.get(f"/users/getReview?user_id={user_id}")
        assert resp.status_code == 200
        data = resp.json()
        if any(pr["pull_request_id"] == "pr-999" for pr in data["pull_requests"]):
            reviewers_with_pr.append(user_id)

    assert len(reviewers_with_pr) == 2, f"Ожидалось 2 ревьювера, получено: {reviewers_with_pr}"


def test_get_user_reviews_not_found(client):
    response = client.get("/users/getReview?user_id=nonexistent")
    assert response.status_code == 404