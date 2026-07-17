import "./globals.css";
import type { ReactNode } from "react";

export const metadata = {
  title: "Helpdesk SaaS",
  description: "Next.js workspace for ticket management SaaS",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

