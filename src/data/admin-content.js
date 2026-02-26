export const adminContent = {
  seo: {
    siteTitle: "Muriuki Executive Driver",
    siteDescription:
      "Executive private driver and travel concierge in Nairobi for airport transfers, business travel, and long-distance mobility.",
    pages: {
      home: {
        title: "Executive Private Driver in Nairobi | Muriuki",
        description:
          "Premium executive transport in Nairobi and beyond with punctual service, safety focus, and long-distance expertise.",
      },
      services: {
        title: "Chauffeur Services | Muriuki Executive Driver",
        description:
          "Airport transfers, Nairobi chauffeur service, and private long-distance trips with professional travel support.",
      },
      highlights: {
        title: "Testimonials & Highlights | Muriuki Executive Driver",
        description:
          "Client feedback, trip highlights, service standards, and verified transport experience across Nairobi and regional routes.",
      },
      about: {
        title: "About Muriuki | Executive Driver Nairobi",
        description:
          "Professional journey, driving philosophy, and service standards for premium private transport in Kenya.",
      },
      contact: {
        title: "Contact Muriuki | Book Your Trip",
        description:
          "Reach out by WhatsApp or Gmail to plan airport transfers, business mobility, and long-distance private travel.",
      },
    },
  },
  brand: {
    name: "Muriuki",
    logoPath: "/profile.jpg",
  },
  availability: {
    isAvailable: true,
    availableLabel: "Available",
    unavailableLabel: "Fully Booked",
  },
  hero: {
    homeBackgroundImage:
      "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=1200&q=80",
  },
  featuredDestinations: [
    "Nairobi",
    "JKIA",
    "Maasai Mara",
    "Amboseli",
    "Naivasha",
    "Tanzania",
    "Uganda",
  ],
  serviceCoverage: {
    initiallyVisibleCount: 8,
    destinations: [
      "Nairobi",
      "JKIA",
      "Westlands",
      "Karen",
      "Kilimani",
      "Lavington",
      "Runda",
      "Gigiri",
      "Naivasha",
      "Nakuru",
      "Nanyuki",
      "Nyeri",
      "Kisumu",
      "Eldoret",
      "Mombasa",
      "Diani",
      "Amboseli National Park",
      "Maasai Mara",
      "Tsavo",
      "Tanzania",
      "Uganda",
      "Rwanda",
    ],
  },
  areasServed: [
    { name: "Nairobi", colorClass: "text-[#e0bc7b]" },
    { name: "JKIA", colorClass: "text-cyan-300" },
    { name: "Maasai Mara", colorClass: "text-emerald-300" },
    { name: "Amboseli National Park", colorClass: "text-amber-300" },
    { name: "Naivasha", colorClass: "text-violet-300" },
    { name: "Tanzania", colorClass: "text-rose-300" },
    { name: "Uganda", colorClass: "text-sky-300" },
  ],
  vehicle: {
    model: "Executive 7-Seater",
    capacity: "Up to 6 passengers + luggage",
    details: [
      {
        title: "Air-conditioned comfort",
        description: "Climate-controlled cabin for comfortable city and long-distance travel.",
        image: "/vehicle/air-conditioned-comfort.jpg",
      },
      {
        title: "Clean, executive-ready interior",
        description: "Professional interior presentation maintained before every client pickup.",
        image: "/vehicle/executive-interior.jpg",
      },
      {
        title: "Long-distance travel optimized",
        description: "Configured for road comfort, luggage handling, and stable regional performance.",
        image: "/vehicle/long-distance-optimized.jpg",
      },
    ],
  },
  pricing: {
    showPricing: true,
    sectionTitle: "Pricing Guide",
    sectionSubtitle: "Clear reference pricing. Final rate depends on trip details and timing.",
    plans: [
      {
        name: "Airport Transfer",
        price: "From KES 4,500",
        note: "JKIA to key Nairobi zones",
      },
      {
        name: "Hourly Executive Booking",
        price: "From KES 2,500/hr",
        note: "Minimum booking window applies",
      },
      {
        name: "Long-Distance Private Travel",
        price: "Custom Quote",
        note: "Route-based pricing with clear inclusions",
      },
    ],
  },
  servicesMedia: {
    videos: [
      {
        id: 1,
        title: "Airport transfer experience",
        src: "/videos/airport-transfer.mp4",
        poster: "/videos/airport-transfer-poster.jpg",
      },
      {
        id: 2,
        title: "Executive city drive",
        src: "/videos/executive-city-drive.mp4",
        poster: "/videos/executive-city-drive-poster.jpg",
      },
      {
        id: 3,
        title: "Long-distance trip comfort",
        src: "/videos/long-distance-trip.mp4",
        poster: "/videos/long-distance-trip-poster.jpg",
      },
    ],
  },
  serviceDetails: [
    {
      id: 1,
      bestFor: "Flight arrivals, airport departures, VIP guest pickup",
      includes: ["Flight tracking", "Meet-and-greet coordination", "Luggage handling", "Direct WhatsApp updates"],
    },
    {
      id: 2,
      bestFor: "Business meetings, embassy runs, executive city schedules",
      includes: ["Hourly booking options", "Professional route planning", "Private and discreet movement", "Wait-and-return support"],
    },
    {
      id: 3,
      bestFor: "Safari weekends, family trips, investor countryside tours",
      includes: ["Multi-day trip planning", "Comfort-focused driving style", "Flexible stopovers", "Curated route timing"],
    },
  ],
  highlightStats: [
    {
      title: "Total Trips",
      value: "250+",
      description: "Completed premium trips",
    },
    {
      title: "Years Active",
      value: "5+",
      description: "Professional driving years",
    },
    {
      title: "Availability",
      value: "24/7",
      description: "Live communication support",
    },
    {
      title: "Service Focus",
      value: "VIP",
      description: "Discreet executive movement",
    },
  ],
  proofImages: {
    uberRating: "/proof/uber-rating.jpg",
    boltRating: "/proof/bolt-rating.jpg",
  },
  platformLogos: [
    { name: "Uber", logoPath: "/platforms/uber-logo.png" },
    { name: "Bolt", logoPath: "/platforms/bolt-logo.png" },
  ],
  testimonials: [
    {
      id: 1,
      order: 1,
      quote:
        "Muriuki was punctual, professional, and made our long-distance journey completely stress-free. Communication was clear, and the vehicle was exceptionally clean.",
      author: "Business Traveler, United Kingdom",
      context: "Airport Transfer & Regional Travel",
    },
    {
      id: 2,
      order: 2,
      quote:
        "We booked multi-day transport for family travel, and the service exceeded expectations. Reliable, calm, and highly professional.",
      author: "Diaspora Family, USA",
      context: "Private Long-Distance Booking",
    },
    {
      id: 3,
      order: 3,
      quote:
        "Our Nairobi business schedule had zero delays. Pickup timing, routing, and communication were handled with executive-level precision.",
      author: "Corporate Guest, Germany",
      context: "Full-Day City Mobility",
    },
  ],
  trustStories: [
    {
      id: 1,
      order: 1,
      type: "quote",
      quote:
        "Muriuki was punctual, professional, and made our long-distance journey completely stress-free. Communication was clear, and the vehicle was exceptionally clean.",
      author: "Business Traveler, United Kingdom",
      context: "Airport Transfer & Regional Travel",
    },
    {
      id: 2,
      order: 2,
      type: "quote",
      quote:
        "We booked multi-day transport for family travel, and the service exceeded expectations. Reliable, calm, and highly professional.",
      author: "Diaspora Family, USA",
      context: "Private Long-Distance Booking",
    },
    {
      id: 3,
      order: 3,
      type: "image",
      image: "https://images.unsplash.com/photo-1511919884226-fd3cad34687c?auto=format&fit=crop&w=1200&q=80",
      caption: "Regional executive transfer completed on schedule with client priority routing.",
    },
  ],
  recentTrips: [
    {
      id: 1,
      title: "JKIA Arrival to Westlands",
      route: "Airport transfer",
      date: "Feb 2026",
      image: "https://images.unsplash.com/photo-1471478331149-c72f17e33c73?auto=format&fit=crop&w=1400&q=80",
    },
    {
      id: 2,
      title: "Nairobi to Maasai Mara",
      route: "Private safari travel",
      date: "Jan 2026",
      image: "https://images.unsplash.com/photo-1516939884455-1445c8652f83?auto=format&fit=crop&w=1400&q=80",
    },
    {
      id: 3,
      title: "Corporate City Mobility",
      route: "Business-day schedule",
      date: "Jan 2026",
      image: "https://images.unsplash.com/photo-1485291571150-772bcfc10da5?auto=format&fit=crop&w=1400&q=80",
    },
  ],
};
