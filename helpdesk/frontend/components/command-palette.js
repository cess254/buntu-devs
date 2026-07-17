"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { SearchIcon } from "@/components/icons";
import { Modal } from "@/components/ui/modal";
import { searchCommandItems } from "@/lib/mock-data";

function ResultSection({ title, items, onSelect }) {
  if (!items.length) {
    return null;
  }

  return (
    <section className="command-section">
      <h4>{title}</h4>
      <div className="command-list">
        {items.map((item) => (
          <button className="command-item" key={item.id} onClick={onSelect} type="button">
            <strong>{item.title}</strong>
            <span>{item.subtitle}</span>
          </button>
        ))}
      </div>
    </section>
  );
}

export function CommandPalette({ open, onClose }) {
  const [query, setQuery] = useState("");

  const results = useMemo(() => searchCommandItems(query), [query]);

  return (
    <Modal open={open} onClose={onClose} title="Command Search">
      <div className="command-input-wrap">
        <SearchIcon />
        <input
          autoFocus
          className="ui-input"
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Search tickets, customers, tags, conversations..."
          type="text"
          value={query}
        />
      </div>
      <div className="command-shortcuts">
        <span>F Search</span>
        <span>C Create ticket</span>
        <span>A Assign</span>
        <span>R Resolve</span>
      </div>
      <ResultSection onSelect={onClose} title="Tickets" items={results.tickets} />
      <ResultSection onSelect={onClose} title="Customers" items={results.customers} />
      <ResultSection onSelect={onClose} title="Tags" items={results.tags} />
      <ResultSection onSelect={onClose} title="Conversations" items={results.conversations} />
      <div className="command-footer">
        <Link href="/tickets" onClick={onClose}>
          Open ticket workspace
        </Link>
      </div>
    </Modal>
  );
}
