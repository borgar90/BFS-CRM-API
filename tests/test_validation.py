def test_missing_required_field(client):
    # missing last_name
    resp = client.post('/customers/', json={
        'first_name': 'Bob',
        'email': 'bob@example.com'
    })
    assert resp.status_code == 422


def test_invalid_email(client):
    resp = client.post('/customers/', json={
        'first_name': 'Carol',
        'last_name': 'Jones',
        'email': 'not-an-email'
    })
    assert resp.status_code == 422


def test_phone_validation(client):
    # invalid phone
    resp = client.post('/customers/', json={
        'first_name': 'Dave',
        'last_name': 'Nord',
        'email': 'dave@example.com',
        'phone': '123'  # too short / invalid
    })
    assert resp.status_code == 422

    # valid local norwegian phone
    resp = client.post('/customers/', json={
        'first_name': 'Eve',
        'last_name': 'Oslo',
        'email': 'eve@example.com',
        'phone': '91234567'
    })
    assert resp.status_code == 200

    # valid international +47
    resp = client.post('/customers/', json={
        'first_name': 'Frank',
        'last_name': 'Bergen',
        'email': 'frank@example.com',
        'phone': '+4791234567'
    })
    assert resp.status_code == 200
