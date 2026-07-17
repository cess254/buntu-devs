"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import WorkspaceFrame from "@/components/workspace-frame";
import { Badge, PriorityBadge, StatusBadge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { BarChart, LineChart, PieChart } from "@/components/ui/charts";
import { Skeleton } from "@/components/ui/skeleton";
import { Table } from "@/components/ui/table";
import { agentPerformance, categoryDistribution, dashboardKpis, priorityDistribution, recentTickets, ticketTrend } from "@/lib/mock-data";

export default function DashboardPage() {
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const timer = window.setTimeout(() => setLoading(false), 460);
    return () => window.clearTimeout(timer);
  }, []);

  return (
    <WorkspaceFrame title="Dashboard" subtitle="Operational command center for support teams.">
      <section className="span-12 metric-grid">
        {dashboardKpis.map((metric) => (
          <Card className="metric-card" key={metric.label}>
            <h4>{metric.label}</h4>
            {loading ? <Skeleton style={{ height: 34 }} /> : <strong>{metric.value}</strong>}
            <p>
              <span className={metric.trend.startsWith("-") ? "trend-down" : "trend-up"}>{metric.trend}</span> {metric.comparison}
            </p>
          </Card>
        ))}
      </section>

      <section className="span-8">
        <Card title="Ticket Trend" subtitle="Tickets Created vs Tickets Resolved">
          {loading ? (
            <Skeleton style={{ height: 260 }} />
          ) : (
            <LineChart labels={ticketTrend.labels} first={ticketTrend.created} second={ticketTrend.resolved} firstLabel="Created" secondLabel="Resolved" />
          )}
        </Card>
      </section>

      <section className="span-4 stack">
        <Card title="Tickets by Priority">
          {loading ? <Skeleton style={{ height: 200 }} /> : <BarChart data={priorityDistribution} />}
        </Card>
        <Card title="Tickets by Category">
          {loading ? <Skeleton style={{ height: 220 }} /> : <PieChart data={categoryDistribution} />}
        </Card>
      </section>

      <section className="span-6">
        <Card title="Agent Performance" subtitle="Current week">
          <Table>
            <thead>
              <tr>
                <th>Agent</th>
                <th>Resolved</th>
                <th>Avg resolution</th>
                <th>SLA compliance</th>
              </tr>
            </thead>
            <tbody>
              {agentPerformance.map((agent) => (
                <tr key={agent.name}>
                  <td>{agent.name}</td>
                  <td>{agent.resolved}</td>
                  <td>{agent.avgResolution}</td>
                  <td>
                    <Badge tone="success">{agent.slaCompliance}</Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Card>
      </section>

      <section className="span-6">
        <Card title="Recent Tickets" subtitle="Live queue snapshot">
          <Table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Subject</th>
                <th>Customer</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Assignee</th>
                <th>Last updated</th>
              </tr>
            </thead>
            <tbody>
              {recentTickets.map((ticket) => (
                <tr key={ticket.id}>
                  <td>
                    <Link href={`/tickets/${ticket.id}`}>{ticket.id}</Link>
                  </td>
                  <td>{ticket.subject}</td>
                  <td>{ticket.customer}</td>
                  <td>
                    <PriorityBadge value={ticket.priority} />
                  </td>
                  <td>
                    <StatusBadge value={ticket.status} />
                  </td>
                  <td>{ticket.assignee}</td>
                  <td>{ticket.lastUpdated}</td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Card>
      </section>
    </WorkspaceFrame>
  );
}
