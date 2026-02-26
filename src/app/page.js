import Image from "next/image";
import { getSiteContent } from "@/lib/site-content";

export async function generateMetadata() {
  const { adminContent } = await getSiteContent();
  return {
    title: adminContent.seo.pages.home.title,
    description: adminContent.seo.pages.home.description,
  };
}

const serviceItems = [
  {
    title: "Airport Transfers",
    text: "Reliable airport pickups with luggage support and optimized arrival timing.",
  },
  {
    title: "Corporate Travel",
    text: "Executive city mobility for meetings, events, and high-priority business schedules.",
  },
  {
    title: "Long-Distance Trips",
    text: "Private regional routes with safe driving, comfort stops, and clear communication.",
  },
];

export default async function Home() {
  const { adminContent, services } = await getSiteContent();
  const { hero, highlightStats, featuredDestinations, trustStories } = adminContent;
  const visibleDestinations = featuredDestinations.slice(0, 6);
  const loopDestinations = [...visibleDestinations, ...visibleDestinations];
  const destinationColors = [
    "text-[#e0bc7b]",
    "text-cyan-300",
    "text-emerald-300",
    "text-amber-300",
    "text-violet-300",
    "text-rose-300",
  ];

  return (
    <main className="min-h-screen overflow-x-hidden px-4 pb-14 pt-6 md:px-8">
      <section className="mx-auto max-w-5xl border-b border-slate-200/15 pb-10">
        <div className="grid items-center gap-8 pt-8 md:grid-cols-[1fr_1.02fr]">
          <div>
            <h1 className="font-display text-4xl font-semibold leading-tight text-slate-100 md:text-6xl">
              Professional Private Driver in Nairobi
            </h1>
            <p className="mt-4 text-sm text-slate-300 md:text-base">
              Executive chauffeur service in Nairobi and across East Africa.
            </p>
            <p className="mt-2 text-sm leading-relaxed text-slate-400">
              Trusted 5-star service for international travelers, business professionals, and long-distance private transport.
            </p>
            <a
              href="/contact"
              className="mt-7 inline-flex rounded-full border border-[#c9a15f]/60 bg-[#c9a15f]/10 px-6 py-2.5 text-sm font-semibold text-[#e0bc7b] transition hover:bg-[#c9a15f]/20"
            >
              Book Your Trip
            </a>
          </div>

          <div className="overflow-hidden rounded-lg border border-slate-200/20">
            <Image
              src={hero.homeBackgroundImage}
              alt="Executive driver"
              width={1200}
              height={760}
              priority
              className="h-[320px] w-full object-cover md:h-[380px]"
            />
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-5xl border-b border-slate-200/15 py-10">
        <h2 className="font-display text-3xl font-semibold text-slate-100">Professional Transport Services</h2>
        <p className="mt-2 text-sm text-slate-400">Premium chauffeur service in Nairobi and across East Africa.</p>
        <div className="mt-7 grid gap-5 md:grid-cols-3">
          {(services.length ? services : serviceItems).map((item) => (
            <article key={item.title}>
              <h3 className="text-sm font-semibold text-[#e0bc7b]">{item.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-slate-400">{item.description || item.text}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="mx-auto max-w-5xl border-b border-slate-200/15 py-10">
        <div className="grid gap-8 md:grid-cols-4">
          {highlightStats.map((item) => (
            <div key={item.title}>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{item.title}</p>
              <p className="font-display mt-2 text-4xl font-semibold text-[#e0bc7b]">{item.value}</p>
              <p className="mt-1 text-sm text-slate-400">{item.description}</p>
            </div>
          ))}
        </div>

        <div className="mt-8 flex items-center justify-center gap-3 text-sm">
          <span className="shrink-0 text-slate-300">Serving</span>
          <div className="destination-strip-wrap w-[420px] overflow-hidden">
            <div className="destination-strip-track flex w-max items-center gap-3">
              {loopDestinations.map((destination, index) => (
                <span
                  key={`${destination}-${index}`}
                  className={`${destinationColors[index % destinationColors.length]} shrink-0 font-semibold`}
                >
                  {destination}
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-5xl py-10">
        <h3 className="font-display text-3xl font-semibold text-slate-100">Proven & Trusted</h3>
        <p className="mt-1 text-sm text-slate-400">Book your executive transport with confidence.</p>

        <div className="mt-6 space-y-5">
          {trustStories
            .slice()
            .sort((a, b) => a.order - b.order)
            .slice(0, 3)
            .map((item) =>
              item.type === "image" ? (
                <article key={item.id} className="overflow-hidden rounded-lg border border-slate-200/20">
                  <Image
                    src={item.image}
                    alt={item.caption || "Trusted trip highlight"}
                    width={1200}
                    height={560}
                    className="h-44 w-full object-cover"
                  />
                  {item.caption ? (
                    <p className="px-3 py-2 text-xs text-slate-300">{item.caption}</p>
                  ) : null}
                </article>
              ) : (
                <article key={item.id} className="border-l-2 border-[#c9a15f]/55 pl-4">
                  <p className="text-sm leading-relaxed text-slate-300">&ldquo;{item.quote}&rdquo;</p>
                  <p className="mt-2 text-xs font-semibold text-[#e0bc7b]">{item.author}</p>
                  <p className="text-[11px] uppercase tracking-wide text-slate-500">{item.context}</p>
                </article>
              )
            )}
        </div>

        <a
          href="https://wa.me/YOURNUMBER"
          className="mt-8 inline-flex rounded-full border border-[#c9a15f]/60 bg-[#c9a15f]/10 px-5 py-2 text-sm font-semibold text-[#e0bc7b] transition hover:bg-[#c9a15f]/20"
        >
          WhatsApp Me
        </a>
      </section>
    </main>
  );
}
