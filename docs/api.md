# API Reference

Base URL: http://localhost:4000

Authentication
- See `docs/authentication.md` for the HMAC signing scheme and examples.

Customers
- GET /customers/ : list customers (protected)
- POST /customers/ : create customer (protected)
- GET /customers/{id} : get customer by id (protected)
- PUT /customers/{id} : update customer (protected)
- DELETE /customers/{id} : soft-delete customer (protected)

Customer fields (response)
- id: integer
- first_name, last_name: string (may be empty for deleted records)
- email: string (redacted for deleted records)
- phone: string|null
- company: string|null
- created_at, updated_at, deleted_at: ISO-8601 timestamps (stored UTC)
- contacts: list of nested contact objects

Contacts (nested)
- GET /customers/{customer_id}/contacts : list contacts for customer (protected)
- POST /customers/{customer_id}/contacts : create contact (protected)
- GET /customers/{customer_id}/contacts/{contact_id} : get contact by id (protected)
- PUT /customers/{customer_id}/contacts/{contact_id} : update contact (protected)
- DELETE /customers/{customer_id}/contacts/{contact_id} : soft-delete contact (protected)

Notes
- All endpoints use JSON and standard HTTP status codes.
- Timestamps are stored in UTC and presented in Europe/Oslo in API responses.
- Deleting a customer neutralizes PII fields and sets `is_active=false`.

OpenAPI
- Interactive docs available at `/docs` when the app is running.
- A static OpenAPI YAML is included at `docs/openapi.yaml`.