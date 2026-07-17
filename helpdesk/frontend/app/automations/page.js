"use client";

import { useState } from "react";
import WorkspaceFrame from "@/components/workspace-frame";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Dropdown } from "@/components/ui/dropdown";
import { Table } from "@/components/ui/table";
import { automationRules } from "@/lib/mock-data";

export default function AutomationsPage() {
  const [conditionCount, setConditionCount] = useState(1);
  const [actionCount, setActionCount] = useState(3);

  return (
    <WorkspaceFrame title="Automations" subtitle="Rule builder for trigger-based ticket workflows.">
      <section className="span-7 stack">
        <Card title="Automation Builder" subtitle="IF trigger, optional AND conditions, THEN actions">
          <div className="stack">
            <div className="automation-flow">
              <div className="flow-block">
                <strong>Trigger</strong>
                <p>IF ticket priority = urgent</p>
              </div>
              <span className="flow-arrow">→</span>
              <div className="flow-block">
                <strong>Condition</strong>
                <p>AND status = open</p>
              </div>
              <span className="flow-arrow">→</span>
              <div className="flow-block">
                <strong>Action</strong>
                <p>Assign Tier-2, notify Slack, add urgent tag</p>
              </div>
            </div>

            <div className="inline">
              <Dropdown
                label="Trigger"
                options={[
                  { value: "priority-urgent", label: "Ticket priority = urgent" },
                  { value: "sla-risk", label: "SLA status = at risk" },
                  { value: "vip", label: "Customer tier = enterprise" }
                ]}
                value="priority-urgent"
                onChange={() => {}}
              />
              <Dropdown
                label="Condition"
                options={[
                  { value: "open", label: "Status = open" },
                  { value: "new", label: "Created in last 10 min" },
                  { value: "category", label: "Category = authentication" }
                ]}
                value="open"
                onChange={() => {}}
              />
              <Dropdown
                label="Action"
                options={[
                  { value: "assign", label: "Assign Tier-2 support" },
                  { value: "notify", label: "Send Slack notification" },
                  { value: "tag", label: "Add urgent tag" }
                ]}
                value="assign"
                onChange={() => {}}
              />
            </div>
            <div className="inline">
              <Button onClick={() => setConditionCount((count) => count + 1)} type="button" variant="ghost">
                Add condition
              </Button>
              <Button onClick={() => setActionCount((count) => count + 1)} type="button" variant="ghost">
                Add action
              </Button>
              <Badge tone="info">{conditionCount} conditions</Badge>
              <Badge tone="success">{actionCount} actions</Badge>
              <Button type="button">Save automation</Button>
            </div>
          </div>
        </Card>
      </section>

      <section className="span-5">
        <Card title="Active Rules" subtitle="Current workflow inventory">
          <Table>
            <thead>
              <tr>
                <th>Rule</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {automationRules.map((rule) => (
                <tr key={rule.id}>
                  <td>
                    <strong>{rule.name}</strong>
                    <p className="empty-state">{rule.trigger}</p>
                  </td>
                  <td>
                    <Badge tone={rule.status === "active" ? "success" : "warning"}>{rule.status}</Badge>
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
