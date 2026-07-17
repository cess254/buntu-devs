"use client";

import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import { CommandPalette } from "@/components/command-palette";
import {
  BellIcon,
  ChevronDownIcon,
  CustomerIcon,
  DashboardIcon,
  InsightsIcon,
  IntegrationIcon,
  LightningIcon,
  ReportIcon,
  SearchIcon,
  SettingsIcon,
  SystemIcon,
  TicketIcon,
  UserIcon,
  WorkflowIcon
} from "@/components/icons";
import { Avatar } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import { logout } from "@/lib/api";
import { cx } from "@/lib/utils";
import { getUser } from "@/lib/session";

const NAV_GROUPS = [
  {
    title: "Main",
    items: [
      { label: "Dashboard", href: "/dashboard", icon: DashboardIcon },
      { label: "Tickets", href: "/tickets", icon: TicketIcon, startsWith: true }
    ]
  },
  {
    title: "Ticket Views",
    items: [
      { label: "All Tickets", href: "/tickets?view=all", icon: TicketIcon, view: "all" },
      { label: "My Tickets", href: "/tickets?view=mine", icon: UserIcon, view: "mine" },
      { label: "Unassigned", href: "/tickets?view=unassigned", icon: TicketIcon, view: "unassigned" },
      { label: "Urgent", href: "/tickets?view=urgent", icon: LightningIcon, view: "urgent" }
    ]
  },
  {
    title: "Workflows",
    items: [
      { label: "Automations", href: "/automations", icon: WorkflowIcon },
      { label: "SLA Policies", href: "/sla-policies", icon: WorkflowIcon }
    ]
  },
  {
    title: "Insights",
    items: [
      { label: "Analytics", href: "/analytics", icon: InsightsIcon },
      { label: "Reports", href: "/reports", icon: ReportIcon }
    ]
  },
  {
    title: "System",
    items: [
      { label: "Customers", href: "/customers", icon: CustomerIcon, startsWith: true },
      { label: "Integrations", href: "/integrations", icon: IntegrationIcon },
      { label: "Settings", href: "/settings", icon: SettingsIcon }
    ]
  }
];

function isTypingTarget(element) {
  if (!element) {
    return false;
  }
  const tag = element.tagName?.toLowerCase();
  return tag === "input" || tag === "textarea" || tag === "select" || Boolean(element.isContentEditable);
}

export default function AppShell({ pageTitle, pageSubtitle, children }) {
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const router = useRouter();
  const user = getUser();
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [isLoggingOut, setIsLoggingOut] = useState(false);

  const activeView = searchParams.get("view") || "all";
  const activeLabel = useMemo(() => {
    for (const group of NAV_GROUPS) {
      for (const item of group.items) {
        if (item.view && pathname === "/tickets" && item.view === activeView) {
          return item.label;
        }
        if (!item.view && pathname === item.href) {
          return item.label;
        }
        if (item.startsWith && pathname.startsWith(item.href)) {
          return item.label;
        }
      }
    }
    return "";
  }, [activeView, pathname]);

  useEffect(() => {
    function onKeyDown(event) {
      if (isTypingTarget(event.target)) {
        return;
      }

      const key = String(event.key || "").toLowerCase();
      if (key === "f") {
        event.preventDefault();
        setPaletteOpen(true);
      }
      if (key === "c") {
        event.preventDefault();
        router.push("/tickets?view=all&compose=1");
      }
      if (key === "a") {
        window.dispatchEvent(new CustomEvent("workspace-shortcut", { detail: { action: "assign" } }));
      }
      if (key === "r") {
        window.dispatchEvent(new CustomEvent("workspace-shortcut", { detail: { action: "resolve" } }));
      }
    }

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [router]);

  async function onLogout() {
    if (isLoggingOut) {
      return;
    }
    setIsLoggingOut(true);
    try {
      await logout();
      router.push("/login");
    } finally {
      setIsLoggingOut(false);
    }
  }

  function isItemActive(item) {
    if (item.view) {
      return pathname === "/tickets" && activeView === item.view;
    }
    if (item.startsWith) {
      return pathname.startsWith(item.href);
    }
    return pathname === item.href;
  }

  return (
    <div className="app-shell">
      <aside className="app-sidebar">
        <div className="brand">
          <span className="brand__pill">Multi-tenant</span>
          <h1>AtlasDesk</h1>
          <p>Support operations workspace</p>
        </div>
        <nav className="sidebar-nav">
          {NAV_GROUPS.map((group) => (
            <section className="nav-group" key={group.title}>
              <h2>{group.title}</h2>
              {group.items.map((item) => {
                const Icon = item.icon || SystemIcon;
                return (
                  <Link className={cx("nav-item", isItemActive(item) && "is-active")} href={item.href} key={item.href}>
                    <Icon size={16} />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </section>
          ))}
        </nav>
      </aside>

      <div className="app-workspace">
        <header className="app-topbar">
          <button className="topbar-search" onClick={() => setPaletteOpen(true)} type="button">
            <SearchIcon size={16} />
            <span>Search tickets, customers, tags, conversations</span>
            <kbd>F</kbd>
          </button>
          <div className="topbar-actions">
            <Button href="/tickets?view=all&compose=1" as={Link} icon={<LightningIcon size={14} />}>
              Create Ticket
            </Button>
            <button aria-label="Notifications" className="icon-btn" type="button">
              <BellIcon size={17} />
            </button>
            <div className="profile-wrap">
              <button className="profile-btn" onClick={() => setProfileOpen((open) => !open)} type="button">
                <Avatar name={user?.email || "User"} size="sm" />
                <span>{user?.email || "support@atlasdesk.app"}</span>
                <ChevronDownIcon size={14} />
              </button>
              {profileOpen ? (
                <div className="profile-menu" role="menu">
                  <Link href="/settings" onClick={() => setProfileOpen(false)}>
                    Profile & settings
                  </Link>
                  <button onClick={onLogout} type="button">
                    {isLoggingOut ? "Signing out..." : "Sign out"}
                  </button>
                </div>
              ) : null}
            </div>
          </div>
        </header>

        <main className="app-main">
          <section className="page-head">
            <div>
              <h2>{pageTitle}</h2>
              {pageSubtitle ? <p>{pageSubtitle}</p> : null}
            </div>
            <div className="page-head__active">{activeLabel}</div>
          </section>
          <section className="page-content">{children}</section>
        </main>
      </div>
      <CommandPalette open={paletteOpen} onClose={() => setPaletteOpen(false)} />
    </div>
  );
}
