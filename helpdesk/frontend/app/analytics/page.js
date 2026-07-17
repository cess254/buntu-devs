"use client";

import { useState } from "react";
import WorkspaceFrame from "@/components/workspace-frame";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { BarChart, LineChart } from "@/components/ui/charts";
import { Dropdown } from "@/components/ui/dropdown";
import { Table } from "@/components/ui/table";
import { analyticsSnapshots } from "@/lib/mock-data";

const monthLabels = ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar"];

export default function AnalyticsPage() {
  const [dateRange, setDateRange] = useState("30d");
  const [team, setTeam] = useState("all");
  const [priority, setPriority] = useState("all");
  const [category, setCategory] = useState("all");

  return (
    <WorkspaceFrame title="Analytics" subtitle="Deep operational analytics for support leadership.">
      <section className="span-12">
        <Card>
          <div className="inline">
            <Dropdown
              label="Date range"
              onChange={(event) => setDateRange(event.target.value)}
              options={[
                { value: "7d", label: "Last 7 days" },
                { value: "30d", label: "Last 30 days" },
                { value: "90d", label: "Last 90 days" }
              ]}
              value={dateRange}
            />
            <Dropdown
              label="Team"
              onChange={(event) => setTeam(event.target.value)}
              options={[
                { value: "all", label: "All teams" },
                { value: "tier1", label: "Tier 1" },
                { value: "tier2", label: "Tier 2" }
              ]}
              value={team}
            />
            <Dropdown
              label="Ticket priority"
              onChange={(event) => setPriority(event.target.value)}
              options={[
                { value: "all", label: "All priorities" },
                { value: "urgent", label: "Urgent" },
                { value: "high", label: "High" },
                { value: "medium", label: "Medium" }
              ]}
              value={priority}
            />
            <Dropdown
              label="Category"
              onChange={(event) => setCategory(event.target.value)}
              options={[
                { value: "all", label: "All categories" },
                { value: "billing", label: "Billing" },
                { value: "auth", label: "Authentication" },
                { value: "integrations", label: "Integrations" }
              ]}
              value={category}
            />
          </div>
        </Card>
      </section>

      <section className="span-6">
        <Card title="Ticket Volume Trend">
          <LineChart labels={monthLabels} first={analyticsSnapshots.ticketVolume} second={analyticsSnapshots.ticketVolume.map((value) => value - 12)} firstLabel="Volume" secondLabel="Baseline" />
        </Card>
      </section>

      <section className="span-6">
        <Card title="Average Resolution Time">
          <LineChart labels={monthLabels} first={analyticsSnapshots.avgResolutionHours} second={analyticsSnapshots.avgResolutionHours.map((value) => value + 0.5)} firstLabel="Avg hours" secondLabel="Target" />
        </Card>
      </section>

      <section className="span-6">
        <Card title="Customer Satisfaction">
          <LineChart labels={monthLabels} first={analyticsSnapshots.csat} second={analyticsSnapshots.csat.map(() => 90)} firstLabel="CSAT %" secondLabel="Goal" />
        </Card>
      </section>

      <section className="span-6">
        <Card title="Top Issue Categories">
          <BarChart data={analyticsSnapshots.topCategories} />
        </Card>
      </section>

      <section className="span-12">
        <Card title="Agent Performance Leaderboard">
          <Table>
            <thead>
              <tr>
                <th>Agent</th>
                <th>Resolved</th>
                <th>Average resolution</th>
                <th>SLA compliance</th>
              </tr>
            </thead>
            <tbody>
              {analyticsSnapshots.leaderboard.map((agent) => (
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
    </WorkspaceFrame>
  );
}
