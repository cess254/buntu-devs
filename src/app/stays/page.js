const hotels = [
  {
    name: "Villa Rosa Kempinski",
    city: "Nairobi",
    highlight: "5-star business luxury with premium spa and skyline views.",
    image:
      "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=1400&q=80",
  },
  {
    name: "Hemingways Nairobi",
    city: "Karen",
    highlight: "Boutique suites, private butler service, and quiet exclusivity.",
    image:
      "https://images.unsplash.com/photo-1445019980597-93fa8acb246c?auto=format&fit=crop&w=1400&q=80",
  },
  {
    name: "Saruni Mara",
    city: "Maasai Mara",
    highlight: "Safari luxury with elevated decks and curated private game drives.",
    image:
      "https://images.unsplash.com/photo-1578683010236-d716f9a3f461?auto=format&fit=crop&w=1400&q=80",
  },
];

const homes = [
  {
    name: "Westlands Executive Penthouse",
    type: "Short-stay luxury apartment",
    highlight: "City-facing terrace, concierge support, and secure parking.",
    image:
      "https://images.unsplash.com/photo-1494526585095-c41746248156?auto=format&fit=crop&w=1400&q=80",
  },
  {
    name: "Karen Garden Villa",
    type: "Private furnished house",
    highlight: "Large compound, family-friendly layout, and premium privacy.",
    image:
      "https://images.unsplash.com/photo-1613977257365-aaae5a9817ff?auto=format&fit=crop&w=1400&q=80",
  },
  {
    name: "Kilimani Luxury Residence",
    type: "Modern serviced unit",
    highlight: "Gym, pool access, fast Wi-Fi, and long-stay comfort.",
    image:
      "https://images.unsplash.com/photo-1600585154526-990dced4db0d?auto=format&fit=crop&w=1400&q=80",
  },
];

export default function StaysPage() {
  return (
    <main className="min-h-screen bg-[var(--bg-soft)] px-6 pb-24 pt-14">
      <section className="mx-auto max-w-6xl text-center">
        <p className="reveal-up text-sm font-semibold tracking-[0.16em] text-slate-500">
          CURATED STAYS IN KENYA
        </p>
        <h1 className="font-display reveal-up mt-4 text-4xl font-extrabold text-slate-950 md:text-6xl">
          Best Luxury Hotels and Premium Houses for Visitors
        </h1>
        <p className="reveal-up mx-auto mt-6 max-w-3xl text-lg text-slate-600">
          A handpicked list for diaspora families, executives, and guests arriving in Kenya who need trusted high-end accommodation.
        </p>
      </section>

      <section className="mx-auto mt-14 max-w-6xl" id="luxury-hotels">
        <div className="mb-8 flex items-center justify-between">
          <h2 className="font-display text-3xl font-extrabold text-slate-950">Best Luxury Hotels</h2>
        </div>
        <div className="grid gap-6 md:grid-cols-3">
          {hotels.map((hotel, index) => (
            <article
              key={hotel.name}
              className="reveal-up overflow-hidden rounded-3xl border border-slate-300/80 bg-white shadow-sm transition duration-300 hover:-translate-y-1 hover:shadow-xl"
              style={{ animationDelay: `${120 + index * 80}ms` }}
            >
              <div className="h-52 w-full bg-cover bg-center" style={{ backgroundImage: `url(${hotel.image})` }} />
              <div className="p-6">
                <p className="text-xs font-bold uppercase tracking-widest text-slate-500">{hotel.city}</p>
                <h3 className="mt-3 text-2xl font-bold text-slate-950">{hotel.name}</h3>
                <p className="mt-2 text-slate-600">{hotel.highlight}</p>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="mx-auto mt-16 max-w-6xl" id="premium-houses">
        <div className="mb-8 flex items-center justify-between">
          <h2 className="font-display text-3xl font-extrabold text-slate-950">Best Houses for New Arrivals</h2>
        </div>
        <div className="grid gap-6 md:grid-cols-3">
          {homes.map((home, index) => (
            <article
              key={home.name}
              className="reveal-up overflow-hidden rounded-3xl border border-slate-300/80 bg-white shadow-sm transition duration-300 hover:-translate-y-1 hover:shadow-xl"
              style={{ animationDelay: `${120 + index * 80}ms` }}
            >
              <div className="h-52 w-full bg-cover bg-center" style={{ backgroundImage: `url(${home.image})` }} />
              <div className="p-6">
                <p className="text-xs font-bold uppercase tracking-widest text-slate-500">{home.type}</p>
                <h3 className="mt-3 text-2xl font-bold text-slate-950">{home.name}</h3>
                <p className="mt-2 text-slate-600">{home.highlight}</p>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="mx-auto mt-16 max-w-6xl rounded-3xl border border-slate-300/80 bg-white p-10 text-center">
        <h3 className="font-display text-3xl font-extrabold text-slate-950">Need a custom recommendation?</h3>
        <p className="mx-auto mt-3 max-w-2xl text-slate-600">
          I can recommend hotels, serviced apartments, or houses based on budget, family size, and neighborhood preference.
        </p>
        <div className="mt-8 flex flex-wrap justify-center gap-3">
          <a href="https://wa.me/YOURNUMBER" className="rounded-full bg-slate-950 px-6 py-3 text-sm font-bold uppercase tracking-wide text-white transition hover:bg-slate-800">
            WhatsApp
          </a>
          <a href="mailto:youremail@gmail.com" className="rounded-full border border-slate-300 bg-slate-50 px-6 py-3 text-sm font-bold uppercase tracking-wide text-slate-800 transition hover:bg-slate-100">
            Gmail
          </a>
        </div>
      </section>
    </main>
  );
}
