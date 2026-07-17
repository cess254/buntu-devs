"use client";

import { useState } from "react";
import WorkspaceFrame from "@/components/workspace-frame";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Modal } from "@/components/ui/modal";
import { Tabs } from "@/components/ui/tabs";
import { reportTypes } from "@/lib/mock-data";

export default function ReportsPage() {
  const [activeReport, setActiveReport] = useState(reportTypes[0].key);
  const [scheduleOpen, setScheduleOpen] = useState(false);
  const selected = reportTypes.find((report) => report.key === activeReport) || reportTypes[0];

  return (
    <WorkspaceFrame title="Reports" subtitle="Export and schedule support performance reporting.">
      <section className="span-12">
        <Card title="Report Types" subtitle="Ticket performance, agent productivity, SLA compliance, customer satisfaction">
          <Tabs tabs={reportTypes.map((report) => ({ key: report.key, label: report.title }))} activeKey={activeReport} onChange={setActiveReport} />
          <div className="stack" style={{ marginTop: 16 }}>
            <p>{selected.description}</p>
            <div className="inline">
              {selected.formats.map((format) => (
                <Badge key={format} tone="info">
                  {format}
                </Badge>
              ))}
            </div>
            <div className="inline">
              <Button type="button" variant="secondary">
                Export CSV
              </Button>
              <Button type="button" variant="ghost">
                Export PDF
              </Button>
              <Button onClick={() => setScheduleOpen(true)} type="button">
                Schedule report
              </Button>
            </div>
          </div>
        </Card>
      </section>

      <Modal
        open={scheduleOpen}
        onClose={() => setScheduleOpen(false)}
        title="Schedule Automated Report"
        footer={
          <>
            <Button onClick={() => setScheduleOpen(false)} type="button" variant="ghost">
              Cancel
            </Button>
            <Button onClick={() => setScheduleOpen(false)} type="button">
              Save schedule
            </Button>
          </>
        }
      >
        <div className="stack">
          <label className="ui-field">
            <span className="ui-field__label">Frequency</span>
            <select className="ui-select" defaultValue="weekly">
              <option value="daily">Daily</option>
              <option value="weekly">Weekly</option>
              <option value="monthly">Monthly</option>
            </select>
          </label>
          <label className="ui-field">
            <span className="ui-field__label">Delivery channel</span>
            <select className="ui-select" defaultValue="email">
              <option value="email">Email</option>
              <option value="slack">Slack</option>
            </select>
          </label>
          <label className="ui-field">
            <span className="ui-field__label">Recipients</span>
            <input className="ui-input" defaultValue="support-leads@atlasdesk.app" type="text" />
          </label>
        </div>
      </Modal>
    </WorkspaceFrame>
  );
}
