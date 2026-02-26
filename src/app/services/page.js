import ContactChoiceButton from "@/components/contact-choice-button";
import ServiceCoverageSearch from "@/components/service-coverage-search";
import ServicesVideoStrip from "@/components/services-video-strip";
import Image from "next/image";
import { getSiteContent } from "@/lib/site-content";

export async function generateMetadata() {
  const { adminContent } = await getSiteContent();
  const seo = adminContent?.seo?.pages?.services || {};
  const fallbackSeo = adminContent?.seo?.pages?.home || {};
  return {
    title: seo.title || fallbackSeo.title || "Services",
    description: seo.description || fallbackSeo.description || "Professional transport services.",
  };
}

export default async function ServicesPage() {
  const { adminContent, services } = await getSiteContent();
  const { vehicle, pricing, serviceDetails, serviceCoverage, servicesMedia } = adminContent;
  const contact = adminContent.contact;
  const safeServiceDetails = Array.isArray(serviceDetails) ? serviceDetails : [];
  const safeVehicleDetails = Array.isArray(vehicle?.details) ? vehicle.details : [];
  const safeCoverage = Array.isArray(serviceCoverage?.destinations) ? serviceCoverage.destinations : [];
  const safePlans = Array.isArray(pricing?.plans) ? pricing.plans : [];
  const safeVideos = Array.isArray(servicesMedia?.videos) ? servicesMedia.videos : [];
  const includeChipStyles = [
    "border-cyan-300/40 text-cyan-200 bg-cyan-300/10 hover:bg-cyan-300/20",
    "border-emerald-300/40 text-emerald-200 bg-emerald-300/10 hover:bg-emerald-300/20",
    "border-amber-300/40 text-amber-200 bg-amber-300/10 hover:bg-amber-300/20",
    "border-violet-300/40 text-violet-200 bg-violet-300/10 hover:bg-violet-300/20",
    "border-rose-300/40 text-rose-200 bg-rose-300/10 hover:bg-rose-300/20",
    "border-sky-300/40 text-sky-200 bg-sky-300/10 hover:bg-sky-300/20",
  ];

  return (
    <main className="min-h-screen bg-[var(--bg-soft)] px-6 pb-24 pt-14">
      <section className="mx-auto max-w-5xl border-b border-slate-200/15 pb-10">
        <p className="text-xs font-bold uppercase tracking-[0.18em] text-slate-500">Premium Mobility Offers</p>
        <h1 className="font-display mt-4 text-4xl font-semibold text-slate-100 md:text-6xl">
          Chauffeur Services Built for High-Trust Travel
        </h1>
        <p className="mt-4 max-w-3xl text-lg text-slate-300">
          Punctuality, safety, privacy, and consistent communication from pickup to drop-off.
        </p>
      </section>

      <section className="mx-auto mt-8 max-w-5xl divide-y divide-slate-200/15 border-y border-slate-200/15">
        {services.map((item, index) => {
          const details = safeServiceDetails.find((detail) => detail.id === item.id);
          const bestFor = item.bestFor || details?.bestFor || "";
          const includes = item.includes || details?.includes || [];
          return (
            <article key={item.id} className="grid gap-6 py-8 md:grid-cols-[1fr_1.2fr]">
              <div>
                <div className="text-3xl">{item.icon}</div>
                <h2 className="mt-3 text-2xl font-semibold text-slate-100">{item.title}</h2>
                <p className="mt-2 text-slate-300">{item.description}</p>
                <ContactChoiceButton
                  serviceTitle={item.title}
                  whatsappNumber={contact.whatsappNumber}
                  email={contact.email}
                  className="mt-5 inline-flex rounded-full border border-[#c9a15f]/60 bg-[#c9a15f]/10 px-5 py-2 text-xs font-bold uppercase tracking-wide text-[#e0bc7b] transition hover:bg-[#c9a15f]/20"
                />
              </div>

              <div>
                <p className="text-xs font-bold uppercase tracking-[0.15em] text-slate-500">Best For</p>
                <p className="mt-2 text-sm font-semibold text-slate-200">{bestFor}</p>

                <p className="mt-5 text-xs font-bold uppercase tracking-[0.15em] text-slate-500">What&apos;s Included</p>
                <div className="mt-3 flex flex-wrap gap-2">
                  {includes.map((include, includeIndex) => (
                    <span
                      key={include}
                      className={`rounded-full border px-3 py-1 text-xs font-semibold transition duration-300 hover:-translate-y-0.5 ${includeChipStyles[includeIndex % includeChipStyles.length]}`}
                    >
                      {include}
                    </span>
                  ))}
                </div>
              </div>
            </article>
          );
        })}
      </section>

      <section className="mx-auto mt-10 max-w-5xl border-b border-slate-200/15 pb-10">
        <h3 className="font-display text-3xl font-semibold text-slate-100">Vehicle & Service Standard</h3>
        <p className="mt-3 text-slate-300">{vehicle.model} ({vehicle.capacity})</p>
        <div className="mt-6 grid gap-5 md:grid-cols-3">
          {safeVehicleDetails.map((item) => (
            <article key={item.title}>
              <div className="overflow-hidden rounded-lg border border-slate-200/20">
                <Image
                  src={item.image}
                  alt={item.title}
                  width={700}
                  height={440}
                  className="h-40 w-full object-cover"
                />
              </div>
              <p className="mt-3 text-sm font-semibold text-[#e0bc7b]">{item.title}</p>
              <p className="mt-1 text-xs text-slate-400">{item.description}</p>
            </article>
          ))}
        </div>
      </section>

      <ServiceCoverageSearch
        destinations={safeCoverage}
        initiallyVisibleCount={serviceCoverage.initiallyVisibleCount}
      />

      {pricing.showPricing ? (
        <section className="mx-auto mt-10 max-w-5xl border-b border-slate-200/15 pb-10">
          <h3 className="font-display text-3xl font-semibold text-slate-100">{pricing.sectionTitle}</h3>
          {pricing.sectionSubtitle ? (
            <p className="mt-2 text-sm text-slate-400">{pricing.sectionSubtitle}</p>
          ) : null}
          <div className="mt-6 grid gap-6 md:grid-cols-3">
            {safePlans.map((plan) => (
              <article key={plan.name}>
                <p className="text-xs font-bold uppercase tracking-widest text-slate-500">{plan.name}</p>
                <p className="font-display mt-2 text-3xl font-semibold text-[#e0bc7b]">{plan.price}</p>
                <p className="mt-2 text-sm text-slate-400">{plan.note}</p>
              </article>
            ))}
          </div>
        </section>
      ) : null}

      <ServicesVideoStrip videos={safeVideos} />

      <section className="mx-auto mt-10 max-w-5xl text-center">
        <h3 className="font-display text-3xl font-semibold text-slate-100">Ready to move with confidence?</h3>
        <p className="mx-auto mt-3 max-w-2xl text-slate-300">
          Send your pickup location, date, and destination for a fast confirmation.
        </p>
        <div className="mt-7 flex flex-wrap justify-center gap-3">
          <a href={`https://wa.me/${contact.whatsappNumber}`} className="rounded-full border border-[#c9a15f]/60 bg-[#c9a15f]/10 px-7 py-3 text-sm font-bold uppercase tracking-wide text-[#e0bc7b] transition hover:bg-[#c9a15f]/20">
            WhatsApp Booking
          </a>
          <a href={`mailto:${contact.email}`} className="rounded-full border border-slate-200/20 bg-transparent px-7 py-3 text-sm font-bold uppercase tracking-wide text-slate-200 transition hover:bg-white/5">
            Email Inquiry
          </a>
        </div>
      </section>
    </main>
  );
}
