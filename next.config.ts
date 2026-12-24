import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  poweredByHeader: false,
  // Ikki til ikki alohida layout, umumiy 404 sahifasi shu bilan yoqiladi.
  experimental: { globalNotFound: true },
};

export default nextConfig;
