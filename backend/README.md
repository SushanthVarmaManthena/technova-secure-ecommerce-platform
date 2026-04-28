# TechNova Storefront Backend

Planned backend for the TechNova e-commerce platform.

## Stack

- Django 5 + Django REST Framework
- PostgreSQL
- Redis (sessions, rate limiting, cache)
- Elasticsearch (product search)

## Security scope

- MFA: TOTP (pyotp) with SMS fallback, FIDO2/WebAuthn (python-fido2)
- Risk-based login (device fingerprint + geo/velocity checks)
- Stripe server-side intents + webhook verification (HMAC)
- Session security: httpOnly cookies, SameSite=Lax, TTL, re-auth for sensitive ops
- OWASP Top 10 protections and structured audit logging

## Deliverables

- Auth service (registration, email verification, MFA)
- Catalog + inventory APIs
- Cart + checkout APIs
- Order + payment flows
- Admin endpoints with RBAC
