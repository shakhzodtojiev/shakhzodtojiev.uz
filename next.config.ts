import type { NextConfig } from "next";

// Build paytida o'qiladi: Docker ichida Django shu nom bilan turadi.
const django = new URL(process.env.DJANGO_API_URL ?? "http://django:8000").origin;

const nextConfig: NextConfig = {
  output: "standalone",
  poweredByHeader: false,
  // Admin paneldan yuklangan rasmlar Django'da turadi.
  rewrites: async () => [{ source: "/media/:name", destination: `${django}/media/:name` }],
  // Ikki til ikki alohida layout, umumiy 404 sahifasi shu bilan yoqiladi.
  experimental: {
    globalNotFound: true,
    // Profil rasmi brauzerda kichrayadi, bu esa kichraymay qolgan holat uchun. Django 5 MB gacha oladi.
    serverActions: { bodySizeLimit: "6mb" },
  },
};

export default nextConfig;
