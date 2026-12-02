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
    // Vercel routes /api/* through the root Services configuration.
    // Keep this rewrite only for local development.
    if (process.env.VERCEL) {
      return {
        beforeFiles: [],
        afterFiles: [],
        fallback: [],
      };
    }

    return {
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
