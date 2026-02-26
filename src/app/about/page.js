import { getSiteContent } from "@/lib/site-content";

export async function generateMetadata() {
  const { adminContent } = await getSiteContent();
  const seo = adminContent?.seo?.pages?.about || {};
  const fallbackSeo = adminContent?.seo?.pages?.home || {};
  return {
    title: seo.title || fallbackSeo.title || "About",
    description: seo.description || fallbackSeo.description || "About our executive transport service.",
  };
}

export default async function AboutPage() {
  const { adminContent } = await getSiteContent();
  const areasServed = adminContent.areasServed || [];
  const expectations = [
    "Clean, well-maintained 7-seater vehicle",
    "Transparent pricing with clear scope before travel",
    "Flexible scheduling for meetings and flight timing",
    "Clear communication before arrival and during transfer",
    "Local guidance for visitors and first-time arrivals",
    "Long-distance and cross-border travel readiness",
  ];

  return (
    <main className="min-h-screen bg-[var(--bg-soft)] px-6 pb-24 pt-16">
      <section className="mx-auto max-w-5xl">
        <div className="grid items-center gap-12 border-b border-slate-200/15 pb-12 lg:grid-cols-[1.05fr_0.95fr]">
          <article>
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-slate-500">About Me</p>
            <h1 className="font-display mt-4 text-5xl font-semibold leading-[0.95] text-slate-100 md:text-7xl">Meet Muriuki</h1>
            <p className="mt-3 text-lg font-semibold text-slate-300">Executive Private Driver & Travel Concierge based in Nairobi</p>
            <p className="mt-6 max-w-2xl text-lg leading-relaxed text-slate-300">
              5+ years delivering executive-level mobility solutions for corporate and international clients. Built for punctuality, safety, discretion, and long-distance reliability.
            </p>
            <a href="/contact" className="mt-8 inline-flex rounded-full border border-[#c9a15f]/60 bg-[#c9a15f]/10 px-7 py-3 text-sm font-bold uppercase tracking-wide text-[#e0bc7b] transition hover:bg-[#c9a15f]/20">
              Book a Trip
            </a>
          </article>

          <div className="overflow-hidden rounded-[1rem] border border-slate-200/20">
            <div
              className="h-[470px] w-full bg-cover bg-center grayscale"
              style={{
                backgroundImage:
                  "url('https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=1200&q=80')",
              }}
            />
          </div>
        </div>

        <section className="border-b border-slate-200/15 py-12">
          <h2 className="font-display text-3xl font-semibold text-slate-100 md:text-4xl">Professional Journey</h2>
          <div className="mt-8 grid gap-8 md:grid-cols-2">
            <p className="max-w-xl leading-relaxed text-slate-300">
              I started with city-based transport and expanded into executive private travel. Experience with Uber and Bolt refined discipline, route planning, and service consistency under real operational pressure.
            </p>
            <p className="max-w-xl leading-relaxed text-slate-300">
              Today I support airport transfers, business-day mobility, and regional long-distance routes for international visitors, corporate teams, and diaspora families who require dependable high-trust travel support.
            </p>
          </div>
        </section>

        <section className="border-b border-slate-200/15 py-12">
          <div className="grid gap-6 md:grid-cols-3 md:gap-10">
            <div className="stat-item md:border-r md:border-slate-200/15 md:pr-8" style={{ animationDelay: "80ms" }}>
              <p className="stat-value font-display text-5xl font-semibold text-[#e0bc7b]">250+</p>
              <p className="mt-2 text-sm font-semibold uppercase tracking-wide text-slate-400">Trips Completed</p>
            </div>
            <div className="stat-item md:border-r md:border-slate-200/15 md:pr-8" style={{ animationDelay: "180ms" }}>
              <p className="stat-value font-display text-5xl font-semibold text-[#e0bc7b]">5+</p>
              <p className="mt-2 text-sm font-semibold uppercase tracking-wide text-slate-400">Years Active</p>
            </div>
            <div className="stat-item" style={{ animationDelay: "280ms" }}>
              <p className="stat-value font-display text-4xl font-semibold text-[#e0bc7b]">Long-Distance</p>
              <p className="mt-2 text-sm font-semibold uppercase tracking-wide text-slate-400">Specialist</p>
            </div>
          </div>
        </section>

        <section className="border-b border-slate-200/15 py-12">
          <h2 className="font-display text-3xl font-semibold text-slate-100 md:text-4xl">Driving Philosophy</h2>
          <div className="mt-8 grid gap-8 md:grid-cols-2">
            <div>
              <div className="mb-3 inline-flex h-8 w-8 items-center justify-center rounded-full border border-[#c9a15f]/60 text-sm font-bold text-[#e0bc7b]">1</div>
              <h3 className="text-xl font-semibold text-slate-100">Punctuality</h3>
              <p className="mt-2 text-slate-300">Punctuality protects client schedules and reduces travel stress on high-priority days.</p>
            </div>
            <div>
              <div className="mb-3 inline-flex h-8 w-8 items-center justify-center rounded-full border border-[#c9a15f]/60 text-sm font-bold text-[#e0bc7b]">2</div>
              <h3 className="text-xl font-semibold text-slate-100">Safety</h3>
              <p className="mt-2 text-slate-300">Safety is non-negotiable across city transfers, highway movement, and long-distance routes.</p>
            </div>
            <div>
              <div className="mb-3 inline-flex h-8 w-8 items-center justify-center rounded-full border border-[#c9a15f]/60 text-sm font-bold text-[#e0bc7b]">3</div>
              <h3 className="text-xl font-semibold text-slate-100">Communication</h3>
              <p className="mt-2 text-slate-300">Clear updates before pickup and during travel keep clients informed and fully in control.</p>
            </div>
            <div>
              <div className="mb-3 inline-flex h-8 w-8 items-center justify-center rounded-full border border-[#c9a15f]/60 text-sm font-bold text-[#e0bc7b]">4</div>
              <h3 className="text-xl font-semibold text-slate-100">Vehicle Standards</h3>
              <p className="mt-2 text-slate-300">Clean, executive-ready presentation and well-maintained performance are part of every trip.</p>
            </div>
          </div>
        </section>

        <section className="border-b border-slate-200/15 py-12">
          <h2 className="font-display text-3xl font-semibold text-slate-100 md:text-4xl">What Clients Can Expect</h2>
          <ul className="mt-8 grid gap-x-12 gap-y-4 md:grid-cols-2">
            {expectations.map((item) => (
              <li key={item} className="border-b border-slate-200/15 py-3 text-slate-300">
                {item}
              </li>
            ))}
          </ul>
        </section>

        <section className="py-12">
          <h2 className="font-display text-3xl font-semibold text-slate-100 md:text-4xl">Areas Served</h2>
          <div className="mt-6 flex max-w-3xl flex-wrap gap-x-3 gap-y-2">
            {areasServed.map((area) => (
              <span key={area.name} className={`${area.colorClass} text-sm font-semibold`}>
                {area.name}
              </span>
            ))}
          </div>
          <p className="mt-5 max-w-3xl text-slate-400">
            I enjoy helping visitors experience Kenya with confidence and represent the country through consistent, professional hospitality.
          </p>
        </section>
      </section>

      <section className="mt-8 border-t border-slate-200/15 pt-12 text-center">
        <h2 className="font-display text-3xl font-semibold text-slate-100 md:text-5xl">Planning your visit to Kenya?</h2>
        <p className="mx-auto mt-3 max-w-2xl text-slate-300">Let&apos;s make your travel smooth and stress-free.</p>
        <a href="/contact" className="mt-7 inline-flex rounded-full border border-[#c9a15f]/60 bg-[#c9a15f]/10 px-8 py-3 text-sm font-bold uppercase tracking-wide text-[#e0bc7b] transition hover:bg-[#c9a15f]/20">
          Contact Me
        </a>
      </section>
    </main>
  );
}
