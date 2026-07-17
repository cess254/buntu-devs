# AtlasDesk Frontend (Next.js)

Production-style SaaS interface for multi-tenant support operations.

## UI Architecture

### Shared Layout Shell

All workspace pages use one shell:

1. Topbar (`64px`) with command search, create-ticket CTA, notifications, and user menu
2. Left sidebar (`240px`) with grouped navigation and active states
3. Main content region (`24px` padding) using a responsive 12-column grid

### Design System

Implemented in `components/ui/*` with shared tokens from `app/globals.css`:

1. `Button`
2. `Card`
3. `Table`
4. `LineChart`, `BarChart`, `PieChart`
5. `Badge`
6. `Dropdown`
7. `Avatar`
8. `Tag`
9. `Modal`
10. `Pagination`
11. `Tabs`
12. `Skeleton`

### Navigation Sections

Sidebar groups follow:

1. Main: Dashboard, Tickets
2. Ticket Views: All Tickets, My Tickets, Unassigned, Urgent
3. Workflows: Automations, SLA Policies
4. Insights: Analytics, Reports
5. System: Customers, Integrations, Settings

### Keyboard Shortcuts

Global shortcuts:

1. `F` command search
2. `C` create ticket
3. `A` assign selected tickets
4. `R` resolve selected tickets

## Page Map

1. `/dashboard`: KPI cards, trend charts, distribution charts, agent performance, recent tickets
2. `/tickets`: ticket workspace with search, filters, bulk actions, hover row quick actions, pagination
3. `/tickets/[id]`: two-column detail workspace (conversation + metadata/customer profile)
4. `/automations`: visual trigger-condition-action builder
5. `/sla-policies`: SLA targets and escalation policy management
6. `/customers`: customer database table
7. `/customers/[id]`: profile, tickets, history, metadata
8. `/analytics`: deep analytics with filters and leaderboards
9. `/reports`: report exports and scheduling
10. `/integrations`: integration status table
11. `/settings`: tenant settings controls
12. `/login`: auth entry

## Data Strategy

The interface is scaffolded with domain mock data in `lib/mock-data.js` to support high-fidelity UI architecture and information density. Authentication/session handling remains connected to existing API auth endpoints (`/api/v1/auth/*`).

## Run

```bash
npm install
npm run lint
npm run build
npm run dev
```

Optional `.env.local`:

```env
# Optional override. Default is /proxy-api/v1 (recommended for local dev)
NEXT_PUBLIC_API_BASE_URL=/proxy-api/v1
NEXT_PUBLIC_BACKEND_BASE_URL=http://127.0.0.1:8000
# Optional backend target for Next.js rewrite proxy
NEXT_BACKEND_PROXY_URL=http://127.0.0.1:8000
```
