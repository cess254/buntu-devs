"use client";

import { useMemo, useState } from "react";

export default function ContactChoiceButton({
  className,
  label = "Book This Service",
  serviceTitle = "chauffeur service",
}) {
  const [open, setOpen] = useState(false);

  const contactLinks = useMemo(() => {
    const message = `Hello, I want to book: ${serviceTitle}. Please share availability and pricing.`;
    return {
      whatsapp: `https://wa.me/YOURNUMBER?text=${encodeURIComponent(message)}`,
      gmail: `mailto:youremail@gmail.com?subject=${encodeURIComponent(`Booking Request - ${serviceTitle}`)}&body=${encodeURIComponent(message)}`,
    };
  }, [serviceTitle]);

  return (
    <>
      <button type="button" onClick={() => setOpen(true)} className={className}>
        {label}
      </button>

      {open ? (
        <div className="fixed inset-0 z-[80] flex items-center justify-center bg-slate-900/45 px-4">
          <div className="w-full max-w-md rounded-3xl border border-slate-300/80 bg-white p-6 shadow-2xl">
            <p className="text-xs font-bold uppercase tracking-[0.16em] text-slate-500">Confirm Contact Method</p>
            <h3 className="font-display mt-3 text-2xl font-extrabold text-slate-950">How should I reach you?</h3>
            <p className="mt-2 text-sm text-slate-600">
              Choose your preferred channel for booking <span className="font-semibold text-slate-800">{serviceTitle}</span>.
            </p>

            <div className="mt-6 grid gap-3">
              <a
                href={contactLinks.whatsapp}
                className="rounded-2xl bg-slate-950 px-5 py-3 text-center text-sm font-bold uppercase tracking-wide text-white transition hover:bg-slate-800"
              >
                Continue with WhatsApp
              </a>
              <a
                href={contactLinks.gmail}
                className="rounded-2xl border border-slate-300 bg-white px-5 py-3 text-center text-sm font-bold uppercase tracking-wide text-slate-800 transition hover:bg-slate-100"
              >
                Continue with Gmail
              </a>
            </div>

            <button
              type="button"
              onClick={() => setOpen(false)}
              className="mt-4 w-full rounded-2xl px-5 py-3 text-sm font-semibold text-slate-600 transition hover:bg-slate-100"
            >
              Cancel
            </button>
          </div>
        </div>
      ) : null}
    </>
  );
}
