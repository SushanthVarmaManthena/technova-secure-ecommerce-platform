# TechNova Commit History Plan

## Current repo state

- Source copied from `/home/engineer/Music/projects/technova-storefront` into this student repo.
- Ignored/generated content was skipped by copying with the source `.gitignore`.
- No source `.git` history was copied, so your name and email history are not present here.
- The repository is intentionally left uncommitted.

## Audit summary

- Backend stack: Django 5, DRF, JWT cookie auth, Channels, PostgreSQL-first configuration, security middleware, audit logging.
- Backend apps: `core`, `accounts`, `catalog`, `content`, `media_library`, `settings`, `cart_wishlist`, `blog`, `mailing`, `notifications`, `orders`.
- Frontend stack: Next.js App Router, React 19, TypeScript, Tailwind, Redux Toolkit, Stripe, NextAuth bridge, service-layer API clients.
- Frontend route groups: public storefront in `frontend/src/app/(site)`, customer dashboard in `frontend/src/app/(customer)`, admin panel in `frontend/src/app/(admin)`.
- Ops and delivery: `docker-compose.yml`, `nginx/`, `deployment/production/`, root and frontend run scripts, tooling in `tools/`.

## Recommended commit sequence

This history is best rebuilt as a clean staged sequence from infrastructure to domain apps to frontend integration. Use the exact style `(feat): ...` for consistency.

| # | Commit message | Primary scope |
| --- | --- | --- |
| 1 | `(feat): initialize technova monorepo structure and project documentation` | `.gitignore`, `README.md`, `TODO.md`, `proposal.txt`, root folder layout |
| 2 | `(feat): add local run scripts and container orchestration setup` | `run.sh`, `frontend/run.sh`, `backend/run.sh`, `docker-compose.yml` |
| 3 | `(feat): configure django project settings environment loading and API routing` | `backend/config/`, `backend/manage.py`, backend dependency/config files |
| 4 | `(feat): add backend core health checks json errors metrics and audit logging base` | `backend/core/`, root API handlers, logging middleware |
| 5 | `(feat): implement custom user model profiles and account domain foundation` | `backend/accounts/models.py`, early account migrations, serializers base |
| 6 | `(feat): add registration login logout token refresh and password reset flows` | `backend/accounts/auth_urls.py`, `auth_views.py`, `authentication.py`, auth services |
| 7 | `(feat): add email verification MFA backup codes and risk-based authentication` | `backend/accounts/services/mfa_service.py`, `risk_assessment_service.py`, MFA migrations |
| 8 | `(feat): add roles permissions staff controls and admin user management endpoints` | `backend/accounts/permissions.py`, RBAC models, admin account views and URLs |
| 9 | `(feat): add customer profile preferences and address book management` | `backend/accounts/views.py`, `serializers.py`, `services/address_service.py` |
| 10 | `(feat): build catalog category and product domain models` | `backend/catalog/models.py`, initial catalog migrations |
| 11 | `(feat): add catalog listing detail filtering and related product APIs` | `backend/catalog/views.py`, `serializers.py`, `services/product_service.py`, category services |
| 12 | `(feat): add product variants inventory helpers and review moderation flows` | `backend/catalog/services/inventory_service.py`, review endpoints, admin catalog APIs |
| 13 | `(feat): add cart wishlist persistence and cross-device sync endpoints` | `backend/cart_wishlist/` |
| 14 | `(feat): add homepage content models for hero banners sliders countdowns and testimonials` | `backend/content/models.py`, content serializers, public content APIs |
| 15 | `(feat): add admin CRUD for promotional content and featured marketing sections` | `backend/content/views.py`, admin content URLs and services |
| 16 | `(feat): add SEO and header settings management APIs` | `backend/settings/` |
| 17 | `(feat): add blog categories blog posts and public article endpoints` | `backend/blog/` |
| 18 | `(feat): add secure media library uploads image variants and cleanup utilities` | `backend/media_library/`, media middleware, management utilities |
| 19 | `(feat): add email logging and backend mailing service hooks` | `backend/mailing/` |
| 20 | `(feat): add user notifications preferences unread counters and mark-read flows` | `backend/notifications/` |
| 21 | `(feat): implement order order-item and checkout domain models` | `backend/orders/models.py`, order migrations |
| 22 | `(feat): add coupon validation customer order APIs and admin order operations` | `backend/orders/views.py`, `coupon_service.py`, order admin routes |
| 23 | `(feat): integrate stripe payment intents confirmations webhooks and refunds` | `backend/orders/services/payment_service.py`, payment endpoints |
| 24 | `(feat): add frontend app shell providers API client shared utilities and typed services` | `frontend/src/app/layout.tsx`, `frontend/src/lib/`, `frontend/src/types/`, `frontend/src/services/`, providers |
| 25 | `(feat): build storefront home page marketing sections and public navigation components` | `frontend/src/components/Home`, `Header`, `Footer`, `Navigation`, `frontend/src/app/(site)/page.tsx` |
| 26 | `(feat): add product browsing category landing and search-ready shop pages` | `frontend/src/app/(site)/products*`, `categories/[slug]`, `shop-*`, product/category services |
| 27 | `(feat): add product detail quick view cart sidebar and wishlist experience` | product detail client, common cart UI, wishlist components, relevant Redux slices |
| 28 | `(feat): add checkout flow order placement and stripe payment UI` | `frontend/src/app/(site)/checkout/page.tsx`, order/cart services |
| 29 | `(feat): add sign up sign in email verification and password recovery pages` | `frontend/src/app/(site)/signup`, `signin`, `verify-email`, `forgot-password`, `reset-password` |
| 30 | `(feat): add frontend MFA setup session handling and authenticated user context` | `frontend/src/app/(site)/setup-mfa`, `frontend/src/app/context/AuthContext.tsx`, auth service |
| 31 | `(feat): add customer dashboard for profile orders addresses reviews settings and notifications` | `frontend/src/app/(customer)/`, notification/order/review/account UI |
| 32 | `(feat): add admin dashboard and management screens for products categories customers orders and settings` | `frontend/src/app/(admin)/`, `frontend/src/components/Admin/`, admin services |
| 33 | `(feat): add blog listing blog detail and remaining public informational pages` | `frontend/src/app/(site)/blogs`, `contact`, `privacy-policy`, `terms-conditions`, `error`, `mail-success` |
| 34 | `(feat): add redux state management for cart wishlist quick view product detail and notifications` | `frontend/src/redux/` |
| 35 | `(feat): add production deployment configs for nginx systemd and environment-specific rollout docs` | `nginx/`, `deployment/production/`, `DEPLOYMENT.md` |
| 36 | `(feat): add asset tooling media manifests and final implementation notes` | `tools/`, asset mapping files, `AUTHENTICATION_CHANGES.md`, `implementation_plan.md.resolved` |

## How to rebuild the history cleanly

- Start from the current uncommitted working tree in this student repo.
- For each planned commit, stage only the folders and files listed in that row.
- If a file spans multiple features, keep it with the first commit that makes the feature coherent rather than splitting a file into many tiny partial commits.
- Keep migrations with the feature that introduced the model or behavior.
- Keep frontend service files with the first UI or route group that depends on them.
- Prefer vertical slices over cosmetic batching. A commit should be understandable on its own.

## Practical staging order

- Build backend first through commit 23.
- Then add frontend shared infrastructure in commit 24.
- Then land storefront, auth, customer, and admin UI commits in order.
- Finish with deployment and tooling commits so operational files do not appear before the app they support.
