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
    return {
      // BEFORE filesystem routes — critical: this makes /api/* go to
      // FastAPI, not to _legacy_nextjs/pages/api/*.ts which still exist
      // on disk for preservation.
      beforeFiles: [
        {
          source: '/api/:path*',
          destination: `${process.env.FASTAPI_BACKEND_URL || 'http://127.0.0.1:8000'}/api/:path*`,
        },
      ],
      afterFiles: [],
      fallback: [],
    };
  },
};

module.exports = nextConfig;
