def test_index_page_renders(client, db):
    response = client.get('/')
    assert response.status_code == 200


def test_healthcheck(client):
    response = client.get('/healthcheck/')
    assert response.status_code == 200
