/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  async rewrites() {
    const backendOrigin = (process.env.NEXT_BACKEND_PROXY_URL || "http://127.0.0.1:8000").replace(/\/$/, "");
    return [
      {
        source: "/proxy-api/v1/:path*",
        destination: `${backendOrigin}/api/v1/:path*`
      }
    ];
  }
};

export default nextConfig;
