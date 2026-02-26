import "./globals.css";
import { Manrope, Sora } from "next/font/google";

import Navbar from "@/components/navbar"; 
import { getSiteContent } from "@/lib/site-content";

const manrope = Manrope({
  subsets: ["latin"],
  variable: "--font-manrope",
});

const sora = Sora({
  subsets: ["latin"],
  variable: "--font-sora",
});

export async function generateMetadata() {
  const { adminContent } = await getSiteContent();

  return {
    title: {
      default: adminContent.seo.siteTitle,
      template: `%s | ${adminContent.brand.name}`,
    },
    description: adminContent.seo.siteDescription,
  };
}

export default async function RootLayout({ children }) {
  const { adminContent } = await getSiteContent();

  return (
    <html lang="en">
      <body className={`${manrope.variable} ${sora.variable}`}>
        
        <Navbar brand={adminContent.brand} availability={adminContent.availability} />
        
       
        {children}
      </body>
    </html>
  );
}
