def test_create_creator(client, auth_headers):
    response = client.post(
        "/creators",
        data={"name": "Ana", "instagram_username": "@ana", "goal_per_month": 3},
        headers=auth_headers,
    )
    assert response.status_code in (200, 303)


def test_create_creator_rejects_duplicate_username(client, auth_headers):
    client.post(
        "/creators",
        data={"name": "Ana", "instagram_username": "ana"},
        headers=auth_headers,
    )
    response = client.post(
        "/creators",
        data={"name": "Ana 2", "instagram_username": "ana"},
        headers=auth_headers,
    )
    assert response.status_code == 400


def test_toggle_and_delete_require_login(client):
    response = client.post("/creators/1/toggle")
    assert response.status_code == 401

    response = client.post("/creators/1/delete")
    assert response.status_code == 401
