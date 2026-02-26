import { client } from "@/lib/sanity";
import { urlFor } from "@/lib/image";
import { adminContent as fallbackAdminContent } from "@/data/admin-content";
import { services as fallbackServices } from "@/data/services";

const CONTENT_QUERY = `{
  "settings": *[_type == "siteSettings"][0],
  "services": *[_type == "service"] | order(coalesce(order, 999) asc),
  "stays": *[_type == "stay"] | order(coalesce(order, 999) asc)
}`;

function resolveImage(source, fallback) {
  if (!source) return fallback;
  if (typeof source === "string") return source;
  try {
    return urlFor(source).width(1800).quality(85).url();
  } catch {
    return fallback;
  }
}

function normalizeServices(sanityServices, adminContent) {
  if (!Array.isArray(sanityServices) || sanityServices.length === 0) {
    return fallbackServices;
  }

  return sanityServices.map((service, index) => {
    const detail = adminContent.serviceDetails?.[index];
    return {
      id: service.id ?? index + 1,
      title: service.title ?? fallbackServices[index]?.title ?? "Service",
      description: service.description ?? fallbackServices[index]?.description ?? "",
      icon: service.icon ?? fallbackServices[index]?.icon ?? "",
      bestFor: service.bestFor ?? detail?.bestFor ?? "",
      includes: service.includes ?? detail?.includes ?? [],
    };
  });
}

function normalizeAdminContent(settings) {
  const merged = {
    ...fallbackAdminContent,
    ...(settings || {}),
  };
  const settingsSeo = settings?.seo || {};
  const fallbackSeo = fallbackAdminContent.seo || {};
  const settingsPages = settingsSeo.pages || {};
  const fallbackPages = fallbackSeo.pages || {};

  merged.seo = {
    ...fallbackSeo,
    ...settingsSeo,
    pages: {
      ...fallbackPages,
      ...settingsPages,
      home: { ...fallbackPages.home, ...(settingsPages.home || {}) },
      about: { ...fallbackPages.about, ...(settingsPages.about || {}) },
      services: { ...fallbackPages.services, ...(settingsPages.services || {}) },
      highlights: { ...fallbackPages.highlights, ...(settingsPages.highlights || {}) },
      contact: { ...fallbackPages.contact, ...(settingsPages.contact || {}) },
    },
  };

  merged.brand = {
    ...fallbackAdminContent.brand,
    ...(settings?.brand || {}),
    logoPath: resolveImage(settings?.brand?.logoPath, fallbackAdminContent.brand.logoPath),
  };

  merged.hero = {
    ...fallbackAdminContent.hero,
    ...(settings?.hero || {}),
    homeBackgroundImage: resolveImage(settings?.hero?.homeBackgroundImage, fallbackAdminContent.hero.homeBackgroundImage),
  };

  merged.availability = {
    ...fallbackAdminContent.availability,
    ...(settings?.availability || {}),
  };

  merged.featuredDestinations =
    Array.isArray(settings?.featuredDestinations) && settings.featuredDestinations.length > 0
      ? settings.featuredDestinations
      : fallbackAdminContent.featuredDestinations;

  merged.serviceCoverage = {
    ...fallbackAdminContent.serviceCoverage,
    ...(settings?.serviceCoverage || {}),
    destinations:
      Array.isArray(settings?.serviceCoverage?.destinations) &&
      settings.serviceCoverage.destinations.length > 0
        ? settings.serviceCoverage.destinations
        : fallbackAdminContent.serviceCoverage.destinations,
  };

  merged.areasServed =
    Array.isArray(settings?.areasServed) && settings.areasServed.length > 0
      ? settings.areasServed
      : fallbackAdminContent.areasServed;

  merged.contact = {
    whatsappNumber:
      settings?.contact?.whatsappNumber ||
      fallbackAdminContent?.contact?.whatsappNumber ||
      process.env.NEXT_PUBLIC_WHATSAPP_NUMBER ||
      "YOURNUMBER",
    email:
      settings?.contact?.email ||
      fallbackAdminContent?.contact?.email ||
      process.env.NEXT_PUBLIC_CONTACT_EMAIL ||
      "youremail@gmail.com",
  };

  merged.proofImages = {
    uberRating: resolveImage(settings?.proofImages?.uberRating, fallbackAdminContent.proofImages.uberRating),
    boltRating: resolveImage(settings?.proofImages?.boltRating, fallbackAdminContent.proofImages.boltRating),
  };

  merged.platformLogos = (settings?.platformLogos || fallbackAdminContent.platformLogos).map((item) => ({
    ...item,
    logoPath: resolveImage(item.logoPath, item.logoPath),
  }));

  merged.vehicle = {
    ...fallbackAdminContent.vehicle,
    ...(settings?.vehicle || {}),
    details: (settings?.vehicle?.details || fallbackAdminContent.vehicle.details).map((item, index) => ({
      ...item,
      image: resolveImage(item.image, fallbackAdminContent.vehicle.details[index]?.image || ""),
    })),
  };

  merged.trustStories = (settings?.trustStories || fallbackAdminContent.trustStories).map((item) => ({
    ...item,
    image: resolveImage(item.image, item.image),
  }));

  merged.recentTrips = (settings?.recentTrips || fallbackAdminContent.recentTrips).map((item) => ({
    ...item,
    image: resolveImage(item.image, item.image),
  }));

  merged.servicesMedia = {
    ...fallbackAdminContent.servicesMedia,
    ...(settings?.servicesMedia || {}),
    videos: (settings?.servicesMedia?.videos || fallbackAdminContent.servicesMedia.videos).map((video) => ({
      ...video,
      src: resolveImage(video.src, video.src),
      poster: resolveImage(video.poster, video.poster),
    })),
  };

  merged.pricing = {
    ...fallbackAdminContent.pricing,
    ...(settings?.pricing || {}),
    plans:
      Array.isArray(settings?.pricing?.plans) && settings.pricing.plans.length > 0
        ? settings.pricing.plans
        : fallbackAdminContent.pricing.plans,
  };

  merged.highlightStats =
    Array.isArray(settings?.highlightStats) && settings.highlightStats.length > 0
      ? settings.highlightStats
      : fallbackAdminContent.highlightStats;

  merged.testimonials =
    Array.isArray(settings?.testimonials) && settings.testimonials.length > 0
      ? settings.testimonials
      : fallbackAdminContent.testimonials;

  merged.faqs =
    Array.isArray(settings?.faqs) && settings.faqs.length > 0
      ? settings.faqs
      : fallbackAdminContent.faqs || [];

  return merged;
}

export async function getSiteContent() {
  try {
    const data = await client.fetch(CONTENT_QUERY);
    const adminContent = normalizeAdminContent(data?.settings);
    const services = normalizeServices(data?.services, adminContent);
    const stays = Array.isArray(data?.stays) ? data.stays : [];
    return { adminContent, services, stays };
  } catch {
    return {
      adminContent: normalizeAdminContent(null),
      services: fallbackServices,
      stays: [],
    };
  }
}
