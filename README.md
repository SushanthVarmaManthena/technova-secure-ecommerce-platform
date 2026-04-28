# TechNova Secure Ecommerce Platform

TechNova is a full-stack ecommerce platform with a Django backend and a Next.js frontend. The project includes customer storefront flows, account security features, admin management tools, content management, media handling, notifications, and payment support.

## Stack

- Backend: Django 5, Django REST Framework, PostgreSQL, Channels, JWT cookie authentication
- Frontend: Next.js App Router, React 19, TypeScript, Tailwind CSS, Redux Toolkit
- Payments and security: Stripe integration, MFA flows, audit logging, security middleware
- Deployment: Docker Compose, Nginx, systemd production service definitions

## Project structure

- `backend/`: Django API and domain apps
- `frontend/`: Next.js storefront, customer dashboard, and admin panel
- `deployment/`: production deployment configs and service definitions
- `nginx/`: reverse proxy configuration
- `tools/`: utility scripts and asset support files

## Backend apps

- `accounts`: authentication, MFA, risk checks, profiles, addresses, RBAC
- `catalog`: categories, products, variants, inventory, reviews
- `cart_wishlist`: cart, wishlist, sync flows
- `content`: hero banners, sliders, countdowns, testimonials, promotions
- `settings`: SEO and header settings
- `blog`: blog categories and posts
- `media_library`: secure uploads, media records, image variants
- `notifications`: user notifications and preferences
- `mailing`: email logging and mailing hooks
- `orders`: orders, coupons, payments, Stripe webhook flows
- `core`: health checks, audit logging, metrics, shared middleware

## Frontend areas

- Public storefront in `frontend/src/app/(site)`
- Customer dashboard in `frontend/src/app/(customer)`
- Admin panel in `frontend/src/app/(admin)`
- Shared services, types, utilities, and Redux state in `frontend/src/services`, `frontend/src/types`, `frontend/src/lib`, and `frontend/src/redux`

## Local development

- Root orchestration: `docker-compose.yml`
- Root helper script: `run.sh`
- Frontend helper script: `frontend/run.sh`
- Backend helper script: `backend/run.sh`

Environment setup depends on backend PostgreSQL settings and frontend runtime variables. Review the project scripts and deployment notes before starting services.

