def test_contacts_crud(client):
    # create a customer first
    resp = client.post('/customers/', json={
        'first_name': 'ACME',
        'last_name': 'Inc',
        'email': 'acme@example.com'
    })
    assert resp.status_code == 200
    customer = resp.json()
    cid = customer['id']

    # list contacts (empty)
    resp = client.get(f'/customers/{cid}/contacts')
    assert resp.status_code == 200
    assert resp.json() == []

    # create contact
    resp = client.post(f'/customers/{cid}/contacts', json={
        'first_name': 'John',
        'last_name': 'Doe',
        'email': 'john.doe@example.com',
        'phone': '91234567'
    })
    assert resp.status_code == 200
    contact = resp.json()
    assert contact['first_name'] == 'John'
    contact_id = contact['id']

    # get contact via nested route
    resp = client.get(f'/customers/{cid}/contacts/{contact_id}')
    assert resp.status_code == 200

    # list contacts (one)
    resp = client.get(f'/customers/{cid}/contacts')
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    # update contact
    resp = client.put(f'/customers/{cid}/contacts/{contact_id}', json={'phone': '+4791234567'})
    assert resp.status_code == 200
    assert resp.json()['phone'] == '+4791234567'

    # delete contact
    resp = client.delete(f'/customers/{cid}/contacts/{contact_id}')
    assert resp.status_code == 200
    assert resp.json()['ok'] is True


def test_contact_bad_parent(client):
    # non-existent customer
    resp = client.post('/customers/9999/contacts', json={'first_name': 'X', 'last_name': 'Y'})
    assert resp.status_code == 404

    # create customer and contact then try to get with wrong parent
    resp = client.post('/customers/', json={'first_name': 'Z', 'last_name': 'Corp', 'email': 'z@x.com'})
    cid = resp.json()['id']
    resp = client.post(f'/customers/{cid}/contacts', json={'first_name': 'A', 'last_name': 'B'})
    contact_id = resp.json()['id']
    # fetch with wrong customer id
    resp = client.get(f'/customers/{cid+1}/contacts/{contact_id}')
    assert resp.status_code == 404
