"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import AppShell from "@/components/app-shell";
import { Card } from "@/components/ui/card";
import { getAccessToken } from "@/lib/session";

export default function WorkspaceFrame({ title, subtitle, children }) {
  const router = useRouter();
  const [ready, setReady] = useState(false);
  const [authorized, setAuthorized] = useState(false);

  useEffect(() => {
    const hasToken = Boolean(getAccessToken());
    if (!hasToken) {
      router.push("/login");
      return;
    }
    setAuthorized(true);
    setReady(true);
  }, [router]);

  if (!ready) {
    return (
      <div className="login-wrap">
        <Card className="span-12" title="Loading workspace">
          Validating session...
        </Card>
      </div>
    );
  }

  if (!authorized) {
    return null;
  }

  return (
    <AppShell pageTitle={title} pageSubtitle={subtitle}>
      {children}
    </AppShell>
  );
}
