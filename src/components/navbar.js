"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import Image from "next/image";

const navItems = [
  { href: "/", label: "Home" },
  { href: "/about", label: "About me" },
  { href: "/services", label: "Services" },
  { href: "/highlights", label: "Testimonials & highlights" },
  { href: "/contact", label: "Get in touch" },
];

export default function Navbar({
  brand = { name: "Muriuki", logoPath: "/profile.jpg" },
  availability = { isAvailable: true, availableLabel: "Available", unavailableLabel: "Fully Booked" },
}) {
  const pathname = usePathname();
  const availabilityLabel = availability.isAvailable
    ? availability.availableLabel
    : availability.unavailableLabel;
  const availabilityClasses = availability.isAvailable
    ? "border-[#c9a15f]/50 bg-[#c9a15f]/10 text-[#e0bc7b]"
    : "border-rose-200/50 bg-rose-900/30 text-rose-200";
  const statusDotClasses = availability.isAvailable ? "bg-[#e0bc7b]" : "bg-rose-300";

  return (
    <nav className="sticky top-0 z-50 px-4 pt-4 md:px-8">
      <div className="mx-auto flex w-full max-w-5xl items-center justify-between gap-4 rounded-xl border border-slate-200/15 bg-[#0b1323]/85 px-4 py-2.5 shadow-xl shadow-black/35 backdrop-blur">
        <Link href="/" className="flex min-w-0 items-center gap-3">
          <Image
            src={brand.logoPath}
            alt="Profile logo"
            width={40}
            height={40}
            className="h-9 w-9 shrink-0 rounded-full border border-slate-200/30 object-cover"
          />
          <span className="font-display text-sm font-semibold text-slate-100 md:text-base">{brand.name}</span>
        </Link>

        <div className="flex max-w-[52vw] items-center gap-2 overflow-x-auto lg:max-w-none">
          {navItems.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`rounded-full px-4 py-2 text-sm font-semibold transition ${
                  isActive
                    ? "bg-[#c9a15f] text-[#111827]"
                    : "text-slate-300 hover:bg-slate-100/10 hover:text-white"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </div>

        <div className={`inline-flex items-center gap-2 rounded-full border px-3 py-1.5 ${availabilityClasses}`}>
          <span className={`h-2 w-2 rounded-full ${statusDotClasses}`} />
          <span className="text-xs font-bold uppercase tracking-wide">
            {availabilityLabel}
          </span>
        </div>
      </div>
    </nav>
  );
}
