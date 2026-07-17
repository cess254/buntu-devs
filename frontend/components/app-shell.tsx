"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { ReactNode } from "react";

import { clearSession, SessionUser } from "@/lib/session";

type AppShellProps = {
  user: SessionUser;
  children: ReactNode;
};

const BASE_NAV = [
  { href: "/tickets", label: "Tickets", roles: ["admin", "manager", "employee", "observer", "client"] },
  { href: "/tickets?status=pending", label: "Queue", roles: ["admin", "manager", "employee"] },
  { href: "/tickets?status=completed", label: "Resolved", roles: ["admin", "manager", "employee", "observer"] },
  { href: "/login", label: "Switch Account", roles: ["admin", "manager", "employee", "observer", "client"] },
];

export default function AppShell({ user, children }: AppShellProps) {
  const pathname = usePathname();
  const router = useRouter();
  const navItems = BASE_NAV.filter((item) => item.roles.includes(user.role));

  function logout() {
    clearSession();
    router.replace("/login");
  }

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand-block">
          <h1>AtlasDesk</h1>
          <p>Tenant #{user.organization_id}</p>
        </div>
        <nav className="nav">
          {navItems.map((item) => {
            const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
            return (
              <Link key={item.href} href={item.href} className={active ? "nav-link active" : "nav-link"}>
                {item.label}
              </Link>
            );
          })}
        </nav>
        <button onClick={logout} className="ghost-btn" type="button">
          Sign out
        </button>
      </aside>
      <div className="workspace">
        <header className="topbar">
          <div>
            <strong>{user.email}</strong>
            <span className="muted">Role: {user.role}</span>
          </div>
        </header>
        <main className="content">{children}</main>
      </div>
    </div>
  );
}
