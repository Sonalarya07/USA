import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  typescript: { ignoreBuildErrors: true },
  eslint: { ignoreDuringBuilds: true },
  images: {
    remotePatterns: [
      { hostname: "m.media-amazon.com" },
      { hostname: "i5.walmartimages.com" },
      { hostname: "pisces.bbystatic.com" },
      { hostname: "target.scene7.com" },
      { hostname: "i.ebayimg.com" },
    ],
  },
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1",
  },
};

export default nextConfig;
