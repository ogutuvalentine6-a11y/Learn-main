/** @type {import('next').NextConfig} */
const nextConfig = {
  // Keep development Webpack output separate from production builds.
  distDir: process.env.NODE_ENV === "development" ? ".next-dev" : ".next",
  reactStrictMode: true,
  images: {
    domains: ["res.cloudinary.com"],
  },
  env: {
    NEXT_PUBLIC_APP_URL: process.env.NEXT_PUBLIC_APP_URL,
  },
  async rewrites() {
    const backendOrigin =
      process.env.FASTAPI_BACKEND_URL ||
      (process.env.VERCEL ? "" : "http://127.0.0.1:8000");

    if (!backendOrigin) {
      throw new Error("FASTAPI_BACKEND_URL must be configured for Vercel.");
    }

    return {
      beforeFiles: [],
      afterFiles: [
        {
          source: "/api/:path*",
          destination: `${backendOrigin}/api/:path*`,
        },
      ],
      fallback: [],
    };
  },
};

module.exports = nextConfig;
