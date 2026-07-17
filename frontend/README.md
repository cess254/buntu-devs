# Frontend v2 (Deprecated Candidate)

This workspace is no longer the primary v2 frontend.

Use `helpdesk/frontend` as the official API-first frontend for active development and cutover.

## Run

1. `cd helpdesk/frontend`
2. `npm install`
3. `npm run dev`
4. `npm run lint` (TypeScript gate)
5. `npm run build` (production gate)

By default it calls `http://127.0.0.1:8000/api/v1`.

Set `NEXT_PUBLIC_API_BASE_URL` to change the API target.

## Implemented v2 Pages

1. `/login` - JWT login flow and session bootstrap.
2. `/tickets` - tenant-scoped ticket workspace with filters and bulk status updates.
3. `/tickets/[id]` - ticket detail, transitions, and comment thread.
