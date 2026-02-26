"use client";

import { useMemo, useState } from "react";

const items = [
  {
    id: 1,
    category: "Airport",
    title: "JKIA to Westlands Executive Drop",
    date: "Feb 2026",
    detail: "On-time pickup for an early morning investor meeting with luggage support and fast-route planning.",
  },
  {
    id: 2,
    category: "Corporate",
    title: "Full-Day Nairobi Meeting Circuit",
    date: "Feb 2026",
    detail: "Coordinated transfer across three business locations with schedule buffers and wait-and-return support.",
  },
  {
    id: 3,
    category: "Safari",
    title: "Nairobi to Maasai Mara Luxury Road Transfer",
    date: "Jan 2026",
    detail: "Private long-distance route with comfort stops, secure timing, and family-focused travel pacing.",
  },
  {
    id: 4,
    category: "Long Distance",
    title: "Nairobi to Naivasha Private Travel",
    date: "Jan 2026",
    detail: "Day-trip movement for diaspora guests with return scheduling and pre-arranged pickup windows.",
  },
  {
    id: 5,
    category: "Airport",
    title: "Late-Night Arrival Concierge Pickup",
    date: "Dec 2025",
    detail: "Seamless night arrival handling with direct hotel transfer and live status updates.",
  },
  {
    id: 6,
    category: "Corporate",
    title: "Embassy and Office Shuttle Program",
    date: "Dec 2025",
    detail: "Secure professional transfers for a visiting executive team over two consecutive work days.",
  },
];

const filters = ["All", "Airport", "Corporate", "Safari", "Long Distance"];

export default function RecentHighlights() {
  const [activeFilter, setActiveFilter] = useState("All");

  const filteredItems = useMemo(() => {
    if (activeFilter === "All") return items;
    return items.filter((item) => item.category === activeFilter);
  }, [activeFilter]);

  return (
    <section className="mt-12">
      <div className="mb-6 flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
        <div>
          <p className="text-xs font-bold uppercase tracking-[0.16em] text-slate-500">Highlights</p>
          <h2 className="font-display mt-2 text-3xl font-extrabold text-slate-950 md:text-4xl">Recent Trips & Travels</h2>
        </div>
        <div className="flex flex-wrap gap-2">
          {filters.map((filter) => {
            const active = filter === activeFilter;
            return (
              <button
                key={filter}
                type="button"
                onClick={() => setActiveFilter(filter)}
                className={`rounded-full px-4 py-2 text-xs font-bold uppercase tracking-wide transition ${
                  active
                    ? "bg-slate-900 text-white"
                    : "border border-slate-300 bg-white text-slate-700 hover:bg-slate-100"
                }`}
              >
                {filter}
              </button>
            );
          })}
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        {filteredItems.map((item) => (
          <article key={item.id} className="rounded-3xl border border-slate-300/80 bg-white p-6 shadow-sm">
            <div className="flex items-center justify-between gap-3">
              <span className="rounded-full border border-slate-300 bg-slate-50 px-3 py-1 text-xs font-bold uppercase tracking-wide text-slate-700">
                {item.category}
              </span>
              <span className="text-xs font-semibold uppercase tracking-wide text-slate-500">{item.date}</span>
            </div>
            <h3 className="mt-4 text-xl font-bold text-slate-950">{item.title}</h3>
            <p className="mt-2 text-slate-600">{item.detail}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
