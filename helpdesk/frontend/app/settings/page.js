"use client";

import WorkspaceFrame from "@/components/workspace-frame";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

export default function SettingsPage() {
  return (
    <WorkspaceFrame title="Settings" subtitle="Workspace and system configuration for your tenant.">
      <section className="span-6">
        <Card title="General Settings">
          <div className="stack">
            <label className="ui-field">
              <span className="ui-field__label">Workspace name</span>
              <input className="ui-input" defaultValue="AtlasDesk Support" type="text" />
            </label>
            <label className="ui-field">
              <span className="ui-field__label">Default timezone</span>
              <select className="ui-select" defaultValue="UTC">
                <option value="UTC">UTC</option>
                <option value="America/New_York">America/New_York</option>
                <option value="Europe/London">Europe/London</option>
              </select>
            </label>
            <Button type="button">Save changes</Button>
          </div>
        </Card>
      </section>
      <section className="span-6">
        <Card title="Agent Preferences">
          <div className="stack">
            <label className="ui-field">
              <span className="ui-field__label">Default ticket view</span>
              <select className="ui-select" defaultValue="all">
                <option value="all">All Tickets</option>
                <option value="mine">My Tickets</option>
                <option value="urgent">Urgent</option>
              </select>
            </label>
            <label className="ui-field">
              <span className="ui-field__label">Notification mode</span>
              <select className="ui-select" defaultValue="balanced">
                <option value="balanced">Balanced</option>
                <option value="realtime">Real-time</option>
                <option value="digest">Digest only</option>
              </select>
            </label>
            <Button type="button" variant="secondary">
              Update preferences
            </Button>
          </div>
        </Card>
      </section>
    </WorkspaceFrame>
  );
}
