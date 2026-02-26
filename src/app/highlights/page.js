import Image from "next/image";
import { adminContent } from "@/data/admin-content";

export const metadata = {
  title: adminContent.seo.pages.highlights.title,
  description: adminContent.seo.pages.highlights.description,
};

const standards = [
  "Punctual & Schedule-Driven",
  "Safety-First on City & Long Routes",
  "Clear, Consistent Communication",
  "Clean & Executive-Ready Vehicle",
  "Transparent Pricing",
];

export default function HighlightsPage() {
  const { highlightStats, recentTrips, proofImages, testimonials, platformLogos } = adminContent;
  const orderedTestimonials = [...testimonials].sort((a, b) => a.order - b.order);

  return (
    <main className="min-h-screen bg-[var(--bg-soft)] px-6 pb-24 pt-16">
      <section className="mx-auto max-w-5xl">
        <header className="max-w-4xl border-b border-slate-200/15 pb-10">
          <p className="text-xs font-bold uppercase tracking-[0.16em] text-slate-500">Testimonials & Highlights</p>
          <h1 className="font-display mt-4 text-4xl font-semibold text-slate-100 md:text-6xl">
            Trusted & Proven Executive Transport in Nairobi
          </h1>
          <p className="mt-5 text-lg leading-relaxed text-slate-300">
            My service is built on consistency, punctuality, safety, and long-distance expertise. Every trip is planned to protect your schedule.
          </p>
        </header>

        <section className="border-b border-slate-200/15 py-10">
          <h2 className="font-display text-3xl font-semibold text-slate-100 md:text-4xl">Highlights</h2>
          <div className="mt-8 grid gap-8 md:grid-cols-4">
            {highlightStats.map((item) => (
              <div key={item.title}>
                <p className="text-xs font-bold uppercase tracking-[0.16em] text-slate-500">{item.title}</p>
                <p className="font-display mt-2 text-5xl font-semibold text-[#e0bc7b]">{item.value}</p>
                <p className="mt-2 text-sm text-slate-300">{item.description}</p>
              </div>
            ))}
          </div>

          <div className="mt-10 grid gap-6 md:grid-cols-2">
            <article>
              <p className="text-xs font-bold uppercase tracking-[0.16em] text-slate-500">Uber Rating Proof</p>
              <Image
                src={proofImages.uberRating}
                alt="Uber rating proof"
                width={1200}
                height={520}
                className="mt-3 h-52 w-full rounded-lg border border-slate-200/20 object-cover"
              />
            </article>
            <article>
              <p className="text-xs font-bold uppercase tracking-[0.16em] text-slate-500">Bolt Rating Proof</p>
              <Image
                src={proofImages.boltRating}
                alt="Bolt rating proof"
                width={1200}
                height={520}
                className="mt-3 h-52 w-full rounded-lg border border-slate-200/20 object-cover"
              />
            </article>
          </div>

          <div className="mt-10 grid gap-10 md:grid-cols-2">
            <div>
              <h3 className="text-lg font-semibold text-slate-100">Regional Coverage</h3>
              <ul className="mt-4 space-y-2 text-slate-300">
                <li>Nairobi</li>
                <li>Maasai Mara</li>
                <li>Amboseli National Park</li>
                <li>Tanzania</li>
                <li>Uganda</li>
              </ul>
            </div>
            <div>
              <h3 className="text-lg font-semibold text-slate-100">Professional Standards</h3>
              <div className="mt-4 space-y-3">
                {standards.map((item) => (
                  <p key={item} className="text-sm font-bold uppercase tracking-wide text-slate-300">
                    {item}
                  </p>
                ))}
              </div>
            </div>
          </div>
        </section>

        <section className="border-b border-slate-200/15 py-10">
          <h2 className="font-display text-3xl font-semibold text-slate-100 md:text-4xl">Recent Trips & Travels</h2>
          <div className="mt-8 grid gap-6 md:grid-cols-3">
            {recentTrips.map((trip) => (
              <article key={trip.id}>
                <Image
                  src={trip.image}
                  alt={trip.title}
                  width={1200}
                  height={520}
                  className="h-52 w-full rounded-lg object-cover"
                />
                <p className="mt-3 text-xs font-bold uppercase tracking-[0.14em] text-slate-500">
                  {trip.route} | {trip.date}
                </p>
                <h3 className="mt-2 text-xl font-semibold text-slate-100">{trip.title}</h3>
              </article>
            ))}
          </div>
        </section>

        <section className="border-b border-slate-200/15 py-10">
          <h2 className="font-display text-3xl font-semibold text-slate-100 md:text-4xl">Client Feedback</h2>
          <div className="mt-8 space-y-6">
            {orderedTestimonials.map((testimonial) => (
              <article key={testimonial.id} className="border-l-2 border-[#c9a15f]/60 pl-5">
                <p className="text-lg leading-relaxed text-slate-300">&ldquo;{testimonial.quote}&rdquo;</p>
                <p className="mt-4 text-sm font-semibold text-[#e0bc7b]">{testimonial.author}</p>
                <p className="mt-1 text-xs font-semibold uppercase tracking-wide text-slate-500">{testimonial.context}</p>
              </article>
            ))}
          </div>
        </section>

        <section className="py-10">
          <p className="text-sm text-slate-400">Experience across ride-hailing platforms including Uber and Bolt.</p>
          <div className="mt-5 flex flex-wrap items-center gap-4">
            {platformLogos.map((platform) => (
              <div key={platform.name} className="flex items-center gap-2 border border-slate-200/20 px-3 py-1.5">
                <Image src={platform.logoPath} alt={`${platform.name} logo`} width={20} height={20} className="h-5 w-5 object-contain" />
                <span className="text-sm font-semibold text-slate-300">{platform.name}</span>
              </div>
            ))}
          </div>
        </section>
      </section>

      <section className="mt-12 border-t border-slate-200/15 pt-12 text-center">
        <h2 className="font-display text-3xl font-semibold text-slate-100 md:text-5xl">Planning your trip to Kenya?</h2>
        <p className="mx-auto mt-3 max-w-2xl text-slate-300">Let&apos;s arrange your transport professionally.</p>
        <a href="/contact" className="mt-7 inline-flex rounded-full border border-[#c9a15f]/60 bg-[#c9a15f]/10 px-8 py-3 text-sm font-bold uppercase tracking-wide text-[#e0bc7b] transition hover:bg-[#c9a15f]/20">
          Book Your Trip
        </a>
      </section>
    </main>
  );
}
