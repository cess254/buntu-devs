"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { useParams } from "next/navigation";
import WorkspaceFrame from "@/components/workspace-frame";
import { Avatar } from "@/components/ui/avatar";
import { Badge, PriorityBadge, StatusBadge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Dropdown } from "@/components/ui/dropdown";
import { Table } from "@/components/ui/table";
import { Tag } from "@/components/ui/tag";
import { getTicketById } from "@/lib/mock-data";

export default function TicketDetailPage() {
  const params = useParams();
  const ticketId = params?.id;
  const ticket = useMemo(() => getTicketById(ticketId), [ticketId]);

  const [status, setStatus] = useState(ticket?.status || "open");
  const [priority, setPriority] = useState(ticket?.priority || "high");
  const [assignee, setAssignee] = useState(ticket?.assignee || "Maya Patel");
  const [reply, setReply] = useState("");

  if (!ticket) {
    return (
      <WorkspaceFrame title="Ticket Detail" subtitle="Conversation and metadata workspace.">
        <section className="span-12">
          <Card title="Ticket not found">
            <p className="empty-state">The requested ticket was not found.</p>
            <Button as={Link} href="/tickets" type="button" variant="ghost">
              Back to Tickets
            </Button>
          </Card>
        </section>
      </WorkspaceFrame>
    );
  }

  return (
    <WorkspaceFrame title={`Ticket ${ticket.id}`} subtitle="Collaborative thread, context, and SLA controls in one workspace.">
      <section className="span-8 stack">
        <Card
          title={ticket.subject}
          subtitle={`${ticket.customer} • ${ticket.category}`}
          action={
            <Button as={Link} href="/tickets?view=all" type="button" variant="ghost">
              Back to queue
            </Button>
          }
        >
          <div className="inline">
            <StatusBadge value={status} />
            <PriorityBadge value={priority} />
            <Badge tone={ticket.slaStatus === "at-risk" ? "danger" : "success"}>{ticket.slaStatus === "at-risk" ? "SLA at risk" : "SLA on track"}</Badge>
          </div>
        </Card>

        <Card title="Conversation Thread">
          <div className="stack">
            {ticket.conversation.map((entry) => (
              <article className="conversation-item" key={entry.id}>
                <Avatar name={entry.sender} />
                <div>
                  <div className="conversation-item__meta">
                    <strong>{entry.sender}</strong>
                    <Badge tone={entry.type === "agent" ? "info" : entry.type === "customer" ? "neutral" : entry.type === "internal" ? "warning" : "success"}>
                      {entry.type}
                    </Badge>
                    <span>{entry.timestamp}</span>
                  </div>
                  <p>{entry.content}</p>
                  {entry.attachments.length ? (
                    <div className="inline">
                      {entry.attachments.map((item) => (
                        <Tag key={item}>{item}</Tag>
                      ))}
                    </div>
                  ) : null}
                </div>
              </article>
            ))}
          </div>
        </Card>

        <Card title="Reply Editor" subtitle="Public reply, internal note, or canned response">
          <div className="stack">
            <textarea className="ui-input" onChange={(event) => setReply(event.target.value)} placeholder="Type a reply to the customer..." value={reply} />
            <div className="inline">
              <Button type="button">Send Reply</Button>
              <Button type="button" variant="ghost">
                Add Internal Note
              </Button>
              <Button type="button" variant="secondary">
                Use Template
              </Button>
            </div>
          </div>
        </Card>
      </section>

      <section className="span-4 stack">
        <Card title="Ticket Metadata">
          <div className="metadata-grid">
            <Dropdown
              label="Status"
              onChange={(event) => setStatus(event.target.value)}
              options={[
                { label: "Open", value: "open" },
                { label: "Pending", value: "pending" },
                { label: "Resolved", value: "resolved" }
              ]}
              value={status}
            />
            <Dropdown
              label="Priority"
              onChange={(event) => setPriority(event.target.value)}
              options={[
                { label: "Urgent", value: "urgent" },
                { label: "High", value: "high" },
                { label: "Medium", value: "medium" },
                { label: "Low", value: "low" }
              ]}
              value={priority}
            />
            <Dropdown
              label="Assigned Agent"
              onChange={(event) => setAssignee(event.target.value)}
              options={[
                { label: "Maya Patel", value: "Maya Patel" },
                { label: "Jamal Reed", value: "Jamal Reed" },
                { label: "Sofia Kim", value: "Sofia Kim" },
                { label: "Noah Chen", value: "Noah Chen" }
              ]}
              value={assignee}
            />
            <label>
              Tags
              <div className="inline">
                {ticket.tags.map((item) => (
                  <Tag key={item}>{item}</Tag>
                ))}
              </div>
            </label>
            <label>
              SLA timer
              <div className="inline">
                <Badge tone={ticket.slaStatus === "at-risk" ? "danger" : "success"}>{ticket.slaTimer}</Badge>
              </div>
            </label>
          </div>
        </Card>

        <Card title="Customer Profile Summary">
          <div className="stack">
            <p>
              <strong>Name:</strong> {ticket.customerProfile.name}
            </p>
            <p>
              <strong>Email:</strong> {ticket.customerProfile.email}
            </p>
            <p>
              <strong>Organization:</strong> {ticket.customerProfile.organization}
            </p>
            <Badge tone="info">Previous tickets: {ticket.previousTickets.length}</Badge>
          </div>
        </Card>

        <Card title="Previous Tickets">
          <Table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Subject</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {ticket.previousTickets.map((item) => (
                <tr key={item.id}>
                  <td>
                    <Link href={`/tickets/${item.id}`}>{item.id}</Link>
                  </td>
                  <td>{item.subject}</td>
                  <td>
                    <StatusBadge value={item.status} />
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Card>
      </section>
    </WorkspaceFrame>
  );
}
