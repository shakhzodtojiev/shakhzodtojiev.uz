import type { NextConfig } from "next";

// Read at build time: inside Docker, Django goes by this name.
const django = new URL(process.env.DJANGO_API_URL ?? "http://django:8000").origin;

// Addresses used until 25 December 2026. They keep old links and search results working.
const OLD = {
  maqolalar: "articles",
  yangiliklar: "news",
  hamjamiyat: "community",
  loyihalar: "projects",
  kirish: "login",
  royxat: "signup",
  parol: "password",
  sozlamalar: "settings",
  profil: "members",
  maxfiylik: "privacy",
};

// Pages that had Uzbek words in their address until 27 December 2026.
const RENAMED = {
  "/articles/saytimning-kodi-endi-hammaga-ochiq": "/articles/this-site-is-open-source",
  "/articles/docker-1-dars-birinchi-konteyner": "/articles/first-docker-container",
  "/lessons/docker-noldan": "/lessons/docker-from-zero",
  "/quizzes/docker-1-dars-testi": "/quizzes/first-docker-container",
  "/quizzes/docker-asoslari": "/quizzes/docker-basics",
};

const nextConfig: NextConfig = {
  output: "standalone",
  poweredByHeader: false,
  // Pictures uploaded in the admin panel are served by Django.
  rewrites: async () => [{ source: "/media/:name", destination: `${django}/media/:name` }],
  redirects: async () => [
    ...Object.entries(OLD).map(([from, to]) => ({ source: `/${from}/:rest*`, destination: `/${to}/:rest*`, permanent: true })),
    ...Object.entries(RENAMED).flatMap(([source, destination]) => [
      { source, destination, permanent: true },
      { source: `/en${source}`, destination: `/en${destination}`, permanent: true },
    ]),
  ],
  // The two languages have separate root layouts, this turns on a shared 404 page.
  experimental: {
    globalNotFound: true,
    // Profile pictures are scaled down in the browser, this is for when that fails. Django accepts up to 5 MB.
    serverActions: { bodySizeLimit: "6mb" },
  },
};

export default nextConfig;
