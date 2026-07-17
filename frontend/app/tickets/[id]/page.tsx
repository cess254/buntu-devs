"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import AppShell from "@/components/app-shell";
import { apiRequest } from "@/lib/api";
import { getAccessToken, getSessionUser, SessionUser } from "@/lib/session";

type TicketDetail = {
  id: number;
  title: string;
  description: string;
  status: string;
  priority: string;
  client_name?: string;
  technician_email?: string;
  created_at: string;
  deadline?: string | null;
};

type TicketResponse = {
  data: TicketDetail;
};

type CommentRow = {
  id: number;
  content: string;
  is_public: boolean;
  created_at: string;
  user_email?: string;
  client_name?: string;
};

type CommentResponse = {
  data: {
    results: CommentRow[];
  };
};

export default function TicketDetailPage() {
  const params = useParams<{ id: string }>();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [token, setToken] = useState("");
  const [sessionReady, setSessionReady] = useState(false);
  const [ticket, setTicket] = useState<TicketDetail | null>(null);
  const [comments, setComments] = useState<CommentRow[]>([]);
  const [comment, setComment] = useState("");
  const [visibility, setVisibility] = useState("internal");
  const [nextStatus, setNextStatus] = useState("pending_approval");
  const [transitionReason, setTransitionReason] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    setUser(getSessionUser());
    setToken(getAccessToken());
    setSessionReady(true);
  }, []);

  const loadTicket = useCallback(async () => {
    if (!token || !user) {
      return;
    }
    setLoading(true);
    setError("");
    try {
      const ticketResponse = await apiRequest<TicketResponse>(`/tickets/${params.id}/`, {
        token,
        organizationId: user.organization_id,
      });
      setTicket(ticketResponse.data);

      const commentResponse = await apiRequest<CommentResponse>(`/tickets/${params.id}/comments/`, {
        token,
        organizationId: user.organization_id,
      });
      setComments(commentResponse.data.results);
    } catch (err: any) {
      setError(err.message || "Failed to load ticket");
    } finally {
      setLoading(false);
    }
  }, [params.id, token, user]);

  useEffect(() => {
    if (sessionReady) {
      loadTicket();
    }
  }, [loadTicket, sessionReady]);

  async function submitComment() {
    if (!token || !user || !comment.trim()) {
      return;
    }

    setError("");
    try {
      await apiRequest(`/tickets/${params.id}/comments/`, {
        method: "POST",
        token,
        organizationId: user.organization_id,
        body: JSON.stringify({ content: comment, visibility }),
      });
      setComment("");
      await loadTicket();
    } catch (err: any) {
      setError(err.message || "Comment failed");
    }
  }

  async function submitTransition() {
    if (!token || !user || !nextStatus) {
      return;
    }

    setError("");
    try {
      await apiRequest(`/tickets/${params.id}/transition/`, {
        method: "POST",
        token,
        organizationId: user.organization_id,
        body: JSON.stringify({ to_status: nextStatus, reason: transitionReason }),
      });
      setTransitionReason("");
      await loadTicket();
    } catch (err: any) {
      setError(err.message || "Transition failed");
    }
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
          <p className="muted">Sign in before viewing a ticket.</p>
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
          <h2>{ticket ? `#${ticket.id} ${ticket.title}` : "Ticket detail"}</h2>
          {ticket ? (
            <p>
              {ticket.status} | {ticket.priority} | {ticket.client_name || "No client"}
            </p>
          ) : (
            <p className="muted">Loading ticket...</p>
          )}
        </div>
        <Link href="/tickets" className="btn alt">
          Back to list
        </Link>
      </section>

      <section className="panel grid grid-2">
        <article>
          <h3>Description</h3>
          <p>{ticket?.description || "No description"}</p>
          <p className="muted">Technician: {ticket?.technician_email || "Unassigned"}</p>
          <p className="muted">Created: {ticket ? new Date(ticket.created_at).toLocaleString() : "-"}</p>
          <p className="muted">Deadline: {ticket?.deadline ? new Date(ticket.deadline).toLocaleString() : "-"}</p>
        </article>
        <article>
          <h3>Transition</h3>
          <div className="grid">
            <select value={nextStatus} onChange={(event) => setNextStatus(event.target.value)}>
              <option value="pending">Pending</option>
              <option value="pending_approval">Pending Approval</option>
              <option value="completed">Completed</option>
              <option value="rejected">Rejected</option>
            </select>
            <textarea
              value={transitionReason}
              onChange={(event) => setTransitionReason(event.target.value)}
              rows={3}
              placeholder="Reason for transition"
            />
            <button className="btn" onClick={submitTransition} type="button" disabled={loading}>
              Update Status
            </button>
          </div>
        </article>
      </section>

      <section className="panel grid grid-2">
        <article>
          <h3>Add Comment</h3>
          <div className="grid">
            <textarea
              value={comment}
              onChange={(event) => setComment(event.target.value)}
              rows={5}
              placeholder="Write a comment"
            />
            <select value={visibility} onChange={(event) => setVisibility(event.target.value)}>
              <option value="public">Public</option>
              <option value="internal">Internal</option>
            </select>
            <button className="btn" onClick={submitComment} type="button" disabled={loading || !comment.trim()}>
              Post Comment
            </button>
          </div>
        </article>
        <article>
          <h3>Thread</h3>
          <div className="grid">
            {comments.map((item) => (
              <div key={item.id} className="comment">
                <strong>{item.user_email || item.client_name || "Unknown"}</strong>
                <p>{item.content}</p>
                <div className="inline">
                  <span className={`badge ${item.is_public ? "pending" : "completed"}`}>
                    {item.is_public ? "public" : "internal"}
                  </span>
                  <span className="muted">{new Date(item.created_at).toLocaleString()}</span>
                </div>
              </div>
            ))}
            {comments.length === 0 ? <p className="muted">No comments yet.</p> : null}
          </div>
        </article>
      </section>
      {error ? <p className="error">{error}</p> : null}
    </AppShell>
  );
}
