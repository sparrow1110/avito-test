def test_create_pr(client, sample_team_data):
    client.post("/team/add", json=sample_team_data)

    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1"
    }

    response = client.post("/pullRequest/create", json=pr_data)
    assert response.status_code == 201
    data = response.json()
    assert data["pr"]["pull_request_id"] == "pr-1"
    assert data["pr"]["author_id"] == "u1"
    assert data["pr"]["status"] == "OPEN"

    assert len(data["pr"]["assigned_reviewers"]) == 2
    assert "u1" not in data["pr"]["assigned_reviewers"]


def test_create_pr_author_not_found(client):
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "nonexistent"
    }
    response = client.post("/pullRequest/create", json=pr_data)
    assert response.status_code == 404


def test_create_pr_already_exists(client, sample_team_data):
    client.post("/team/add", json=sample_team_data)
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1"
    }
    client.post("/pullRequest/create", json=pr_data)

    response = client.post("/pullRequest/create", json=pr_data)
    assert response.status_code == 409
    assert response.json()["detail"]["error"]["code"] == "PR_EXISTS"


def test_merge_pr(client, sample_team_data):
    client.post("/team/add", json=sample_team_data)
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1"
    }
    client.post("/pullRequest/create", json=pr_data)

    response = client.post("/pullRequest/merge", json={"pull_request_id": "pr-1"})
    assert response.status_code == 200
    data = response.json()
    assert data["pr"]["status"] == "MERGED"
    assert data["pr"]["mergedAt"] is not None


def test_merge_pr_idempotent(client, sample_team_data):
    client.post("/team/add", json=sample_team_data)
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1"
    }
    client.post("/pullRequest/create", json=pr_data)

    client.post("/pullRequest/merge", json={"pull_request_id": "pr-1"})

    response = client.post("/pullRequest/merge", json={"pull_request_id": "pr-1"})
    assert response.status_code == 200
    assert response.json()["pr"]["status"] == "MERGED"


def test_reassign_reviewer(client, sample_team_data):
    client.post("/team/add", json=sample_team_data)
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1"
    }
    create_response = client.post("/pullRequest/create", json=pr_data)

    assigned_reviewers = create_response.json()["pr"]["assigned_reviewers"]
    print("DEBUG assigned reviewers:", assigned_reviewers)

    if not assigned_reviewers:
        pytest.skip("No reviewers assigned - cannot test reassignment")

    old_reviewer = assigned_reviewers[0]

    team_response = client.get("/team/get?team_name=backend")
    team_members = [member["user_id"] for member in team_response.json()["members"]]
    available_candidates = [uid for uid in team_members if
                            uid != "u1" and uid != old_reviewer and uid not in assigned_reviewers]
    print("DEBUG available candidates:", available_candidates)

    if not available_candidates:
        pytest.skip("No available candidates for reassignment")

    reassign_data = {
        "pull_request_id": "pr-1",
        "old_user_id": old_reviewer
    }
    response = client.post("/pullRequest/reassign", json=reassign_data)

    assert response.status_code == 200
    data = response.json()
    assert "replaced_by" in data
    assert data["replaced_by"] in available_candidates


def test_reassign_on_merged_pr(client, sample_team_data):
    client.post("/team/add", json=sample_team_data)
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1"
    }
    client.post("/pullRequest/create", json=pr_data)
    client.post("/pullRequest/merge", json={"pull_request_id": "pr-1"})

    reassign_data = {
        "pull_request_id": "pr-1",
        "old_user_id": "u2"
    }
    response = client.post("/pullRequest/reassign", json=reassign_data)
    assert response.status_code == 409
    assert response.json()["detail"]["error"]["code"] == "PR_MERGED"