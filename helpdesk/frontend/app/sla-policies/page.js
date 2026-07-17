"use client";

import WorkspaceFrame from "@/components/workspace-frame";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Table } from "@/components/ui/table";
import { slaPolicies } from "@/lib/mock-data";

export default function SlaPoliciesPage() {
  return (
    <WorkspaceFrame title="SLA Policies" subtitle="Define first-response and resolution targets by priority.">
      <section className="span-8">
        <Card title="SLA Targets">
          <Table>
            <thead>
              <tr>
                <th>Priority</th>
                <th>First response</th>
                <th>Resolution</th>
                <th>Escalation rules</th>
              </tr>
            </thead>
            <tbody>
              {slaPolicies.map((policy) => (
                <tr key={policy.priority}>
                  <td>
                    <Badge tone={policy.priority === "Urgent" ? "danger" : policy.priority === "High" ? "warning" : "info"}>{policy.priority}</Badge>
                  </td>
                  <td>{policy.firstResponse}</td>
                  <td>{policy.resolution}</td>
                  <td>{policy.escalation.join(" • ")}</td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Card>
      </section>

      <section className="span-4 stack">
        <Card title="Escalation Actions">
          <div className="stack">
            <Badge tone="warning">Notify agent</Badge>
            <Badge tone="info">Notify manager</Badge>
            <Badge tone="danger">Escalate ticket</Badge>
            <Button type="button">Save policy changes</Button>
          </div>
        </Card>
      </section>
    </WorkspaceFrame>
  );
}
