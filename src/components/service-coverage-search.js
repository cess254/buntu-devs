"use client";

import { useMemo, useState } from "react";

export default function ServiceCoverageSearch({ destinations = [], initiallyVisibleCount = 8 }) {
  const [query, setQuery] = useState("");

  const normalizedQuery = query.trim().toLowerCase();

  const visibleDestinations = useMemo(() => {
    if (!normalizedQuery) {
      return destinations.slice(0, initiallyVisibleCount);
    }

    return destinations.filter((destination) =>
      destination.toLowerCase().includes(normalizedQuery)
    );
  }, [destinations, initiallyVisibleCount, normalizedQuery]);

  return (
    <section className="mx-auto mt-10 max-w-5xl border-b border-slate-200/15 pb-10">
      <h3 className="font-display text-3xl font-semibold text-slate-100">Service Coverage</h3>
      <p className="mt-3 text-sm text-slate-300">
        Can&apos;t see your destination? Search here...
      </p>

      <input
        type="text"
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder="Search destination"
        className="mt-4 w-full rounded-lg border border-slate-200/20 bg-white/5 px-4 py-3 text-sm text-slate-100 outline-none placeholder:text-slate-500 focus:border-[#c9a15f]/60"
      />

      <div className="mt-4 flex flex-wrap gap-2">
        {visibleDestinations.map((destination) => (
          <span
            key={destination}
            className="rounded-full border border-slate-200/20 bg-transparent px-3 py-1 text-xs font-semibold text-slate-300 transition hover:border-[#c9a15f]/40 hover:text-[#e0bc7b]"
          >
            {destination}
          </span>
        ))}
      </div>

      {visibleDestinations.length === 0 ? (
        <p className="mt-4 text-sm text-slate-400">
          No matching destination found yet. Reach out for custom route support.
        </p>
      ) : null}
    </section>
  );
}
