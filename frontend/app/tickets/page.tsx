"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";

import AppShell from "@/components/app-shell";
import { apiRequest } from "@/lib/api";
import { getAccessToken, getSessionUser, SessionUser } from "@/lib/session";

type TicketRow = {
  id: number;
  title: string;
  status: string;
  priority: string;
  client_name?: string;
  created_at: string;
};

type TicketListResponse = {
  data: {
    results: TicketRow[];
  };
};

export default function TicketsPage() {
  const [user, setUser] = useState<SessionUser | null>(null);
  const [token, setToken] = useState("");
  const [sessionReady, setSessionReady] = useState(false);
  const [tickets, setTickets] = useState<TicketRow[]>([]);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [priorityFilter, setPriorityFilter] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [bulkStatus, setBulkStatus] = useState("completed");

  useEffect(() => {
    setUser(getSessionUser());
    setToken(getAccessToken());
    setSessionReady(true);
  }, []);

  const loadTickets = useCallback(async () => {
    if (!token || !user) {
      return;
    }

    setLoading(true);
    setError("");
    const query = new URLSearchParams({ limit: "100" });
    if (statusFilter) {
      query.set("status", statusFilter);
    }
    if (priorityFilter) {
      query.set("priority", priorityFilter);
    }

    try {
      const response = await apiRequest<TicketListResponse>(`/tickets/?${query.toString()}`, {
        token,
        organizationId: user.organization_id,
      });
      setTickets(response.data.results);
      setSelectedIds([]);
    } catch (err: any) {
      setError(err.message || "Failed to load tickets");
    } finally {
      setLoading(false);
    }
  }, [priorityFilter, statusFilter, token, user]);

  useEffect(() => {
    if (sessionReady) {
      loadTickets();
    }
  }, [loadTickets, sessionReady]);

  const stats = useMemo(() => {
    const total = tickets.length;
    const pending = tickets.filter((ticket) => ticket.status === "pending").length;
    const completed = tickets.filter((ticket) => ticket.status === "completed").length;
    const high = tickets.filter((ticket) => ticket.priority === "high").length;
    return { total, pending, completed, high };
  }, [tickets]);

  async function applyBulkStatus() {
    if (!token || !user || selectedIds.length === 0) {
      return;
    }

    setLoading(true);
    setError("");
    try {
      await apiRequest("/tickets/", {
        method: "PATCH",
        token,
        organizationId: user.organization_id,
        body: JSON.stringify({
          ticket_ids: selectedIds,
          updates: { status: bulkStatus },
        }),
      });
      await loadTickets();
    } catch (err: any) {
      setError(err.message || "Bulk update failed");
      setLoading(false);
    }
  }

  function toggleTicket(ticketId: number, checked: boolean) {
    setSelectedIds((current) => {
      if (checked) {
        if (current.includes(ticketId)) {
          return current;
        }
        return [...current, ticketId];
      }
      return current.filter((id) => id !== ticketId);
    });
  }

  if (!sessionReady) {
    return (
      <main style={{ maxWidth: 520, margin: "4rem auto", padding: "0 1rem" }}>
        <div className="panel">
          <h2>Loading workspace...</h2>
        </div>
      </main>
    );
  }

  if (!user || !token) {
    return (
      <main style={{ maxWidth: 520, margin: "4rem auto", padding: "0 1rem" }}>
        <div className="panel">
          <h2>Session required</h2>
          <p className="muted">Sign in before opening the ticket workspace.</p>
          <Link href="/login" className="btn">
            Go to Login
          </Link>
        </div>
      </main>
    );
  }

  return (
    <AppShell user={user}>
      <section className="panel hero">
        <div>
          <h2>Ticket Workspace</h2>
          <p>Tenant-scoped list, filters, and bulk status updates via `/api/v1`.</p>
        </div>
        <button className="btn alt" onClick={loadTickets} type="button" disabled={loading}>
          {loading ? "Refreshing..." : "Refresh"}
        </button>
      </section>

      <section className="kpis">
        <div className="kpi">
          <h3>{stats.total}</h3>
          <p>Visible tickets</p>
        </div>
        <div className="kpi">
          <h3>{stats.pending}</h3>
          <p>Pending</p>
        </div>
        <div className="kpi">
          <h3>{stats.completed}</h3>
          <p>Completed</p>
        </div>
        <div className="kpi">
          <h3>{stats.high}</h3>
          <p>High priority</p>
        </div>
      </section>

      <section className="panel grid">
        <div className="grid grid-4">
          <div>
            <label htmlFor="status">Status</label>
            <select id="status" value={statusFilter} onChange={(event) => setStatusFilter(event.target.value)}>
              <option value="">All</option>
              <option value="pending">Pending</option>
              <option value="pending_approval">Pending Approval</option>
              <option value="completed">Completed</option>
              <option value="rejected">Rejected</option>
            </select>
          </div>
          <div>
            <label htmlFor="priority">Priority</label>
            <select id="priority" value={priorityFilter} onChange={(event) => setPriorityFilter(event.target.value)}>
              <option value="">All</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </select>
          </div>
          <div>
            <label htmlFor="bulk-status">Bulk status</label>
            <select id="bulk-status" value={bulkStatus} onChange={(event) => setBulkStatus(event.target.value)}>
              <option value="pending">Pending</option>
              <option value="pending_approval">Pending Approval</option>
              <option value="completed">Completed</option>
              <option value="rejected">Rejected</option>
            </select>
          </div>
          <div style={{ display: "flex", alignItems: "flex-end", gap: "0.5rem" }}>
            <button className="btn alt" onClick={loadTickets} type="button" disabled={loading}>
              Apply Filters
            </button>
            <button className="btn" onClick={applyBulkStatus} type="button" disabled={loading || selectedIds.length === 0}>
              Update {selectedIds.length || ""}
            </button>
          </div>
        </div>
        {error ? <p className="error">{error}</p> : null}
      </section>

      <section className="panel ticket-list">
        {tickets.map((ticket) => (
          <article key={ticket.id} className="ticket-row">
            <input
              type="checkbox"
              checked={selectedIds.includes(ticket.id)}
              onChange={(event) => toggleTicket(ticket.id, event.target.checked)}
              aria-label={`Select ticket ${ticket.id}`}
            />
            <div>
              <h4>
                <Link href={`/tickets/${ticket.id}`}>#{ticket.id} {ticket.title}</Link>
              </h4>
              <p>
                {ticket.client_name || "No client"} | {new Date(ticket.created_at).toLocaleString()}
              </p>
            </div>
            <div className="inline">
              <span className={`badge ${ticket.status}`}>{ticket.status.replace("_", " ")}</span>
              <span className="badge pending">{ticket.priority}</span>
            </div>
          </article>
        ))}
        {tickets.length === 0 && !loading ? <p className="muted">No tickets returned for current filters.</p> : null}
      </section>
    </AppShell>
  );
}
