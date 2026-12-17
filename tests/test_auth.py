def test_dashboard_requires_auth(client):
    response = client.get("/")
    assert response.status_code == 401


def test_dashboard_rejects_wrong_credentials(client):
    import base64

    token = base64.b64encode(b"test:wrong").decode()
    response = client.get("/", headers={"Authorization": f"Basic {token}"})
    assert response.status_code == 401


def test_dashboard_accepts_correct_credentials(client, auth_headers):
    response = client.get("/", headers=auth_headers)
    assert response.status_code == 200
