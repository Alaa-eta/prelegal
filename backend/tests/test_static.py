def test_root_serves_login_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.text == "login page"


def test_client_route_serves_its_page(client):
    response = client.get("/draft")
    assert response.status_code == 200
    assert response.text == "draft page"


def test_unknown_path_serves_404_page(client):
    response = client.get("/missing")
    assert response.status_code == 404
    assert response.text == "not found page"
