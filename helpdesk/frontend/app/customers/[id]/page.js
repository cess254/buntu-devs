"use client";

import Link from "next/link";
import { useMemo } from "react";
import { useParams } from "next/navigation";
import WorkspaceFrame from "@/components/workspace-frame";
import { Badge, StatusBadge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Table } from "@/components/ui/table";
import { customers, tickets } from "@/lib/mock-data";

export default function CustomerDetailPage() {
  const params = useParams();
  const customer = useMemo(() => customers.find((item) => item.id === params?.id), [params?.id]);
  const customerTickets = useMemo(() => tickets.filter((ticket) => ticket.customerId === params?.id).slice(0, 8), [params?.id]);

  if (!customer) {
    return (
      <WorkspaceFrame title="Customer Profile" subtitle="Profile and ticket history.">
        <section className="span-12">
          <Card title="Customer not found">
            <Button as={Link} href="/customers" type="button" variant="ghost">
              Back to customers
            </Button>
          </Card>
        </section>
      </WorkspaceFrame>
    );
  }

  return (
    <WorkspaceFrame title={customer.name} subtitle="Customer profile, tickets, conversation history, and account metadata.">
      <section className="span-4 stack">
        <Card title="Profile Information">
          <div className="stack">
            <p>
              <strong>Email:</strong> {customer.email}
            </p>
            <p>
              <strong>Organization:</strong> {customer.organization}
            </p>
            <p>
              <strong>Total tickets:</strong> {customer.totalTickets}
            </p>
            <p>
              <strong>Last activity:</strong> {customer.lastActivity}
            </p>
          </div>
        </Card>

        <Card title="Account Metadata">
          <div className="stack">
            <Badge tone="info">Tier: {customer.metadata.tier}</Badge>
            <Badge tone="neutral">Region: {customer.metadata.region}</Badge>
            <Badge tone="warning">Renewal: {customer.metadata.renewalDate}</Badge>
          </div>
        </Card>
      </section>

      <section className="span-8 stack">
        <Card title="Recent Tickets">
          <Table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Subject</th>
                <th>Status</th>
                <th>Priority</th>
                <th>Last updated</th>
              </tr>
            </thead>
            <tbody>
              {customerTickets.map((ticket) => (
                <tr key={ticket.id}>
                  <td>
                    <Link href={`/tickets/${ticket.id}`}>{ticket.id}</Link>
                  </td>
                  <td>{ticket.subject}</td>
                  <td>
                    <StatusBadge value={ticket.status} />
                  </td>
                  <td>{ticket.priority}</td>
                  <td>{ticket.lastUpdated}</td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Card>

        <Card title="Conversation History">
          <div className="stack">
            <article className="conversation-item">
              <div>
                <div className="conversation-item__meta">
                  <strong>{customer.name}</strong>
                  <span>Yesterday 14:02</span>
                </div>
                <p>Can we get an update on the integration outage from this morning?</p>
              </div>
            </article>
            <article className="conversation-item">
              <div>
                <div className="conversation-item__meta">
                  <strong>Maya Patel</strong>
                  <span>Yesterday 14:14</span>
                </div>
                <p>Issue is isolated to a queue worker and mitigation has already been deployed.</p>
              </div>
            </article>
          </div>
        </Card>
      </section>
    </WorkspaceFrame>
  );
}
