# Authentication (API Keys + HMAC Signatures)

This project uses an API-key based authentication scheme where clients hold a secret per API key and never send that secret raw across the wire. Instead clients send a short HMAC-based signature computed with the secret. The server verifies the signature and accepts the request if it matches.

This approach protects the secret from being visible in network logs while providing replay protection (timestamp required).

Overview
- Each API key is a pair: key_id (public identifier) and secret (private). The secret is shown only once when creating the key.
- Clients sign requests with HMAC-SHA256 using the secret. The signature covers method, path, body hash, and timestamp.
- Requests must include these HTTP headers:
  - `X-Api-Key`: the key_id
  - `X-Api-Timestamp`: unix timestamp (seconds)
  - `X-Api-Signature`: hex HMAC-SHA256 signature

Signature calculation (client)
1. Compute body hash:
   - For GET/HEAD requests: body_hash = '' (empty string)
   - Otherwise: body_hash = SHA256(body_bytes).hexdigest()
2. timestamp = str(int(time.time()))
3. message = f"{method.upper()}\n{path}\n{body_hash}\n{timestamp}"  (note the newlines)
4. signature = HMAC_SHA256(secret, message).hexdigest()

Send headers with the request:
- `X-Api-Key: <key_id>`
- `X-Api-Timestamp: <timestamp>`
- `X-Api-Signature: <signature>`

Example (Python client)
```python
import time, hashlib, hmac, requests

def sign_request(secret, method, path, body=b''):
    body_hash = hashlib.sha256(body).hexdigest() if body else ''
    ts = str(int(time.time()))
    msg = f"{method.upper()}\n{path}\n{body_hash}\n{ts}".encode('utf-8')
    sig = hmac.new(secret.encode('utf-8'), msg, hashlib.sha256).hexdigest()
    return ts, sig

# usage
key_id = 'abcd1234'
secret = '...store this safely...'
method = 'POST'
path = '/customers/'
body = b'{"first_name":"ACME","last_name":"Inc","email":"acme@example.com"}'
ts, sig = sign_request(secret, method, path, body)
headers = {
    'X-Api-Key': key_id,
    'X-Api-Timestamp': ts,
    'X-Api-Signature': sig,
    'Content-Type': 'application/json'
}
resp = requests.post('https://api.example.com'+path, headers=headers, data=body)
```

Server verification (what the server does)
1. Read `X-Api-Key`, `X-Api-Timestamp`, `X-Api-Signature` headers.
2. Reject if timestamp is missing/invalid or too far from server time (default skew: 300s).
3. Lookup the API key record by `key_id` and ensure it exists and is not revoked.
4. Recompute expected signature using stored secret and same message construction.
5. Compare signatures in constant time. If equal, allow the request.

Implementation notes in this project
- Server code: `app/auth.py` provides `api_auth_dependency` used as a dependency for the customers router.
- Keys management: `POST /keys/` creates a key and returns `key_id` and `secret` (secret shown only once).
- Tests: unit tests bypass authentication by setting `TESTING=1` in test environment.

Security recommendations
- Use HTTPS always in production to protect headers in transit.
- Consider storing only a one-way derived secret (e.g., hashed) instead of plaintext. This requires changing verification to a derived-key HMAC setup or storing per-key symmetric secrets in a secure vault.
- Implement rotation and revocation: create new keys, revoke old keys (`POST /keys/{key_id}/revoke`).
- Use short-lived secrets or add nonces for extra replay protection if you need stronger guarantees.

Troubleshooting
- If signatures fail, check the exact message concatenation (method, path, body_hash, timestamp) and canonicalization of path (including or excluding query string depending on client/server agreement).
- Ensure client and server clocks are synchronized (NTP) or allow larger skew if necessary.

If you'd like, I can:
- Add a sample curl command that computes the signature client-side (requires small helper script),
- Implement real hashed-secret storage and rotate verification logic,
- Add integration tests that exercise the full auth flow (create-key -> signed request -> success).

