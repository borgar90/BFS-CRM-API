def test_crud_customer(client):
    # create
    resp = client.post('/customers/', json={
        'first_name': 'Alice',
        'last_name': 'Smith',
        'email': 'alice@example.com'
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data['first_name'] == 'Alice'
    cid = data['id']

    # get
    resp = client.get(f'/customers/{cid}')
    assert resp.status_code == 200

    # list
    resp = client.get('/customers/')
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)

    # update
    resp = client.put(f'/customers/{cid}', json={'phone': '91234567'})
    assert resp.status_code == 200
    assert resp.json()['phone'] == '91234567'

    # delete
    resp = client.delete(f'/customers/{cid}')
    assert resp.status_code == 200
