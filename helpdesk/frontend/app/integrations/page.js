"use client";

import WorkspaceFrame from "@/components/workspace-frame";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Table } from "@/components/ui/table";

const integrations = [
  { name: "Slack", status: "Connected", owner: "Ops Team", updated: "Today 08:44" },
  { name: "Salesforce", status: "Connected", owner: "RevOps", updated: "Yesterday 16:12" },
  { name: "Jira", status: "Needs attention", owner: "Platform", updated: "Yesterday 11:20" },
  { name: "Twilio", status: "Connected", owner: "Support Eng", updated: "2 days ago" }
];

export default function IntegrationsPage() {
  return (
    <WorkspaceFrame title="Integrations" subtitle="Manage external systems connected to the support platform.">
      <section className="span-12">
        <Card
          title="Connected Integrations"
          action={
            <Button type="button" variant="secondary">
              Add integration
            </Button>
          }
        >
          <Table>
            <thead>
              <tr>
                <th>Integration</th>
                <th>Status</th>
                <th>Owner</th>
                <th>Last updated</th>
              </tr>
            </thead>
            <tbody>
              {integrations.map((integration) => (
                <tr key={integration.name}>
                  <td>{integration.name}</td>
                  <td>
                    <Badge tone={integration.status === "Connected" ? "success" : "warning"}>{integration.status}</Badge>
                  </td>
                  <td>{integration.owner}</td>
                  <td>{integration.updated}</td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Card>
      </section>
    </WorkspaceFrame>
  );
}
