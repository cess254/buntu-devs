import { adminContent } from "@/data/admin-content";
import { client } from "@/lib/sanity";

const data = await client.fetch(`*[_type == "service"]`);
console.log(data);

export const metadata = {
  title: adminContent.seo.pages.contact.title,
  description: adminContent.seo.pages.contact.description,
};

export default function ContactPage() {

  
  const faqs = [
    {
      q: "How fast do you respond to booking requests?",
      a: "Most requests are acknowledged quickly on WhatsApp. For email inquiries, response is typically within the same day.",
    },
    {
      q: "Can I pre-book airport pickups before arrival in Kenya?",
      a: "Yes. Share your flight details, pickup time, and destination, and your transfer will be arranged in advance.",
    },
    {
      q: "Do you handle long-distance and multi-day trips?",
      a: "Yes. Long-distance and multi-day private transport can be planned with route guidance and clear trip structure.",
    },
    {
      q: "How do pricing confirmations work?",
      a: "You receive a clear rate and scope based on route, timing, and trip type before booking confirmation.",
    },
  ];

  return (
    <main className="min-h-screen bg-[var(--bg-soft)] px-6 pb-24 pt-16">
      <section className="mx-auto max-w-4xl border-y border-slate-200/15 py-12 text-center">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-slate-500">Get In Touch</p>
        <h1 className="font-display mt-4 text-4xl font-semibold text-slate-100 md:text-5xl">
          Contact & Ways to Reach Me
        </h1>
        <p className="mx-auto mt-4 max-w-2xl text-slate-300">
          Share your travel details and receive a fast response with availability and booking confirmation.
        </p>

        <div className="mt-8 grid gap-5 md:grid-cols-2">
          <a href="https://wa.me/YOURNUMBER" className="rounded-lg border border-slate-200/20 bg-white/5 p-5 text-left transition hover:bg-white/10">
            <div className="flex items-center gap-2">
              <span className="inline-flex h-7 w-7 items-center justify-center rounded-full border border-[#c9a15f]/50 text-sm text-[#e0bc7b]">
                W
              </span>
              <p className="text-xs font-bold uppercase tracking-widest text-slate-500">WhatsApp</p>
            </div>
            <p className="mt-2 text-lg font-semibold text-slate-100">Start Chat</p>
            <p className="mt-1 text-sm text-slate-400">Best for immediate booking response</p>
          </a>
          <a href="mailto:youremail@gmail.com" className="rounded-lg border border-slate-200/20 bg-white/5 p-5 text-left transition hover:bg-white/10">
            <div className="flex items-center gap-2">
              <span className="inline-flex h-7 w-7 items-center justify-center rounded-full border border-[#c9a15f]/50 text-sm text-[#e0bc7b]">
                G
              </span>
              <p className="text-xs font-bold uppercase tracking-widest text-slate-500">Gmail</p>
            </div>
            <p className="mt-2 text-lg font-semibold text-slate-100">Send Email</p>
            <p className="mt-1 text-sm text-slate-400">Best for itinerary and pre-planned trips</p>
          </a>
        </div>
      </section>

      <section className="mx-auto mt-10 max-w-4xl border-b border-slate-200/15 pb-12">
        <h2 className="font-display text-3xl font-semibold text-slate-100">FAQs</h2>
        <div className="mt-6 space-y-5">
          {faqs.map((faq) => (
            <article key={faq.q} className="border-l-2 border-[#c9a15f]/60 pl-4">
              <h3 className="text-base font-semibold text-slate-100">{faq.q}</h3>
              <p className="mt-2 text-sm text-slate-300">{faq.a}</p>
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}
