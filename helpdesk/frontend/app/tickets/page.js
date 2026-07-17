"use client";

import Link from "next/link";
import { Suspense, useMemo, useState, useEffect } from "react";
import { useSearchParams } from "next/navigation";
import WorkspaceFrame from "@/components/workspace-frame";
import { FilterIcon, PlusIcon } from "@/components/icons";
import { Badge, PriorityBadge, StatusBadge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Dropdown } from "@/components/ui/dropdown";
import { Modal } from "@/components/ui/modal";
import { Pagination } from "@/components/ui/pagination";
import { Table } from "@/components/ui/table";
import { Tag } from "@/components/ui/tag";
import { tickets } from "@/lib/mock-data";
import { cx } from "@/lib/utils";

const PAGE_SIZE = 12;

function filterByView(rows, view) {
  if (view === "mine") {
    return rows.filter((ticket) => ticket.assignee === "Maya Patel");
  }
  if (view === "unassigned") {
    return rows.filter((ticket) => ticket.numericId % 6 === 0);
  }
  if (view === "urgent") {
    return rows.filter((ticket) => ticket.priority === "urgent");
  }
  return rows;
}

function TicketsWorkspace() {
  const searchParams = useSearchParams();
  const view = searchParams.get("view") || "all";
  const composeParam = searchParams.get("compose");

  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("");
  const [priority, setPriority] = useState("");
  const [assignee, setAssignee] = useState("");
  const [slaStatus, setSlaStatus] = useState("");
  const [selected, setSelected] = useState([]);
  const [page, setPage] = useState(1);
  const [createOpen, setCreateOpen] = useState(Boolean(composeParam));
  const [assignOpen, setAssignOpen] = useState(false);
  const [tagOpen, setTagOpen] = useState(false);

  useEffect(() => {
    setCreateOpen(Boolean(composeParam));
  }, [composeParam]);

  useEffect(() => {
    function onShortcut(event) {
      if (event?.detail?.action === "assign" && selected.length) {
        setAssignOpen(true);
      }
      if (event?.detail?.action === "resolve" && selected.length) {
        setSelected([]);
      }
    }

    window.addEventListener("workspace-shortcut", onShortcut);
    return () => window.removeEventListener("workspace-shortcut", onShortcut);
  }, [selected.length]);

  const filtered = useMemo(() => {
    const lowered = query.toLowerCase().trim();
    let rows = filterByView(tickets, view);
    if (lowered) {
      rows = rows.filter((ticket) => ticket.subject.toLowerCase().includes(lowered) || ticket.id.toLowerCase().includes(lowered) || ticket.customer.toLowerCase().includes(lowered));
    }
    if (status) {
      rows = rows.filter((ticket) => ticket.status === status);
    }
    if (priority) {
      rows = rows.filter((ticket) => ticket.priority === priority);
    }
    if (assignee) {
      rows = rows.filter((ticket) => ticket.assignee === assignee);
    }
    if (slaStatus) {
      rows = rows.filter((ticket) => ticket.slaStatus === slaStatus);
    }
    return rows;
  }, [assignee, priority, query, slaStatus, status, view]);

  useEffect(() => {
    setPage(1);
  }, [assignee, priority, query, slaStatus, status, view]);

  const pageCount = Math.max(Math.ceil(filtered.length / PAGE_SIZE), 1);
  const paged = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  const allOnPageSelected = paged.length > 0 && paged.every((ticket) => selected.includes(ticket.id));

  function toggleAll(checked) {
    if (!checked) {
      setSelected((current) => current.filter((id) => !paged.some((ticket) => ticket.id === id)));
      return;
    }
    setSelected((current) => Array.from(new Set([...current, ...paged.map((ticket) => ticket.id)])));
  }

  function toggleOne(ticketId, checked) {
    setSelected((current) => {
      if (checked) {
        return Array.from(new Set([...current, ticketId]));
      }
      return current.filter((id) => id !== ticketId);
    });
  }

  function clearSelection() {
    setSelected([]);
  }

  return (
    <WorkspaceFrame title="Tickets" subtitle="High-density workspace for queue triage, collaboration, and SLA execution.">
      <section className="span-12">
        <Card>
          <div className="filter-grid">
            <label className="ui-field">
              <span className="ui-field__label">Search tickets</span>
              <input
                className="ui-input"
                onChange={(event) => setQuery(event.target.value)}
                placeholder="Search by ID, subject, customer"
                type="text"
                value={query}
              />
            </label>
            <Dropdown
              label="Status"
              onChange={(event) => setStatus(event.target.value)}
              options={[
                { label: "All", value: "" },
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
                { label: "All", value: "" },
                { label: "Urgent", value: "urgent" },
                { label: "High", value: "high" },
                { label: "Medium", value: "medium" },
                { label: "Low", value: "low" }
              ]}
              value={priority}
            />
            <Dropdown
              label="Assignee"
              onChange={(event) => setAssignee(event.target.value)}
              options={[
                { label: "All", value: "" },
                { label: "Maya Patel", value: "Maya Patel" },
                { label: "Jamal Reed", value: "Jamal Reed" },
                { label: "Sofia Kim", value: "Sofia Kim" },
                { label: "Noah Chen", value: "Noah Chen" },
                { label: "Iris Flores", value: "Iris Flores" }
              ]}
              value={assignee}
            />
            <Dropdown
              label="SLA Status"
              onChange={(event) => setSlaStatus(event.target.value)}
              options={[
                { label: "All", value: "" },
                { label: "On track", value: "on-track" },
                { label: "At risk", value: "at-risk" }
              ]}
              value={slaStatus}
            />
            <div className="inline">
              <Button icon={<FilterIcon size={14} />} onClick={() => setPage(1)} type="button" variant="secondary">
                Apply
              </Button>
              <Button icon={<PlusIcon size={14} />} onClick={() => setCreateOpen(true)} type="button">
                New
              </Button>
            </div>
          </div>
        </Card>
      </section>

      <section className="span-12">
        <Card title="Ticket Table" subtitle={`${filtered.length} results`}>
          <div className="bulk-bar">
            <div className="inline">
              <Badge tone="info">{selected.length} selected</Badge>
              <span className="empty-state">Shortcuts: A assign, R resolve</span>
            </div>
            <div className="inline">
              <Button disabled={!selected.length} onClick={() => setAssignOpen(true)} type="button" variant="ghost">
                Assign agent
              </Button>
              <Button disabled={!selected.length} onClick={() => {}} type="button" variant="ghost">
                Change status
              </Button>
              <Button disabled={!selected.length} onClick={() => setTagOpen(true)} type="button" variant="ghost">
                Add tag
              </Button>
              <Button disabled={!selected.length} onClick={clearSelection} type="button" variant="danger">
                Resolve tickets
              </Button>
            </div>
          </div>

          <Table>
            <thead>
              <tr>
                <th>
                  <input checked={allOnPageSelected} onChange={(event) => toggleAll(event.target.checked)} type="checkbox" />
                </th>
                <th>Ticket ID</th>
                <th>Subject</th>
                <th>Customer</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Assigned agent</th>
                <th>Last updated</th>
                <th>SLA timer</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {paged.map((ticket) => (
                <tr key={ticket.id}>
                  <td>
                    <input checked={selected.includes(ticket.id)} onChange={(event) => toggleOne(ticket.id, event.target.checked)} type="checkbox" />
                  </td>
                  <td>{ticket.id}</td>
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
                  <td>
                    <span className={cx("ui-tag", ticket.slaStatus === "at-risk" && "ui-badge--danger")}>{ticket.slaTimer}</span>
                  </td>
                  <td>
                    <div className="table-actions inline">
                      <Button size="sm" variant="ghost" type="button" onClick={() => setAssignOpen(true)}>
                        Assign
                      </Button>
                      <Button size="sm" variant="ghost" type="button">
                        Comment
                      </Button>
                      <Button size="sm" variant="secondary" type="button" onClick={() => toggleOne(ticket.id, false)}>
                        Resolve
                      </Button>
                      <Button as={Link} href={`/tickets/${ticket.id}`} size="sm" type="button" variant="primary">
                        Open Ticket
                      </Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
          {!paged.length ? <p className="empty-state">No tickets match current filters.</p> : null}
          <Pagination onPageChange={setPage} page={page} pageCount={pageCount} />
        </Card>
      </section>

      <Modal
        open={createOpen}
        onClose={() => setCreateOpen(false)}
        title="Create Ticket"
        footer={
          <>
            <Button onClick={() => setCreateOpen(false)} type="button" variant="ghost">
              Cancel
            </Button>
            <Button onClick={() => setCreateOpen(false)} type="button">
              Create ticket
            </Button>
          </>
        }
      >
        <div className="stack">
          <label className="ui-field">
            <span className="ui-field__label">Subject</span>
            <input className="ui-input" placeholder="Customer cannot access account after SSO migration" type="text" />
          </label>
          <label className="ui-field">
            <span className="ui-field__label">Description</span>
            <textarea className="ui-input" placeholder="Add issue context..." />
          </label>
          <div className="inline">
            <Dropdown
              label="Priority"
              options={[
                { value: "urgent", label: "Urgent" },
                { value: "high", label: "High" },
                { value: "medium", label: "Medium" },
                { value: "low", label: "Low" }
              ]}
              value="high"
              onChange={() => {}}
            />
            <Dropdown
              label="Assignee"
              options={[
                { value: "maya", label: "Maya Patel" },
                { value: "jamal", label: "Jamal Reed" }
              ]}
              value="maya"
              onChange={() => {}}
            />
          </div>
        </div>
      </Modal>

      <Modal
        open={assignOpen}
        onClose={() => setAssignOpen(false)}
        title="Assign Tickets"
        footer={
          <>
            <Button onClick={() => setAssignOpen(false)} type="button" variant="ghost">
              Cancel
            </Button>
            <Button onClick={() => setAssignOpen(false)} type="button">
              Assign selected
            </Button>
          </>
        }
      >
        <Dropdown
          label="Assign selected tickets to"
          options={[
            { value: "maya", label: "Maya Patel" },
            { value: "jamal", label: "Jamal Reed" },
            { value: "sofia", label: "Sofia Kim" },
            { value: "noah", label: "Noah Chen" }
          ]}
          value="maya"
          onChange={() => {}}
        />
      </Modal>

      <Modal
        open={tagOpen}
        onClose={() => setTagOpen(false)}
        title="Add Tag"
        footer={
          <>
            <Button onClick={() => setTagOpen(false)} type="button" variant="ghost">
              Cancel
            </Button>
            <Button onClick={() => setTagOpen(false)} type="button">
              Apply tag
            </Button>
          </>
        }
      >
        <div className="inline">
          <Tag>urgent</Tag>
          <Tag>billing</Tag>
          <Tag>onboarding</Tag>
          <Tag>sla-risk</Tag>
        </div>
      </Modal>
    </WorkspaceFrame>
  );
}

export default function TicketsPage() {
  return (
    <Suspense fallback={<div className="login-wrap">Loading ticket workspace...</div>}>
      <TicketsWorkspace />
    </Suspense>
  );
}
