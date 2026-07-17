"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { loadPermissions, login } from "@/lib/api";
import { getAccessToken } from "@/lib/session";
import styles from "./login.module.css";

const BACKEND_BASE_URL = (process.env.NEXT_PUBLIC_BACKEND_BASE_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (getAccessToken()) {
      router.push("/dashboard");
    }
  }, [router]);

  async function onSubmit(event) {
    event.preventDefault();
    if (isSubmitting) {
      return;
    }

    setError("");
    setIsSubmitting(true);
    try {
      await login(email.trim().toLowerCase(), password);
      try {
        await loadPermissions();
      } catch {
        // Permission bootstrap is optional for login completion.
      }
      router.push("/dashboard");
    } catch (err) {
      setError(err.message || "Login failed.");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className={styles.loginRoot}>
      <div className={styles.glowA} />
      <div className={styles.glowB} />
      <section className={styles.loginGrid}>
        <aside className={styles.hero}>
          <span className={styles.pill}>AtlasDesk Support OS</span>
          <h1>One workspace for tickets, SLA, automations, and insights.</h1>
          <p>Handle high-volume queues with command search, workflow automations, and agent-focused collaboration tools.</p>
          <div className={styles.kpis}>
            <article>
              <strong>99.95%</strong>
              <span>Platform uptime</span>
            </article>
            <article>
              <strong>2.4M</strong>
              <span>Tickets/month capacity</span>
            </article>
            <article>
              <strong>&lt; 1 min</strong>
              <span>Median first response</span>
            </article>
          </div>
        </aside>

        <form className={styles.authCard} onSubmit={onSubmit}>
          <div className={styles.cardHead}>
            <h2>Sign in to AtlasDesk</h2>
            <p>Use your tenant credentials to access your support operations workspace.</p>
          </div>

          <label className={styles.field}>
            <span>Email address</span>
            <input
              autoComplete="email"
              className={styles.input}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="name@company.com"
              required
              type="email"
              value={email}
            />
          </label>

          <label className={styles.field}>
            <span>Password</span>
            <input
              autoComplete="current-password"
              className={styles.input}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Your password"
              required
              type="password"
              value={password}
            />
          </label>

          <div className={styles.row}>
            <label className={styles.checkbox}>
              <input type="checkbox" />
              <span>Keep me signed in</span>
            </label>
            <a className={styles.link} href={`${BACKEND_BASE_URL}/accounts/password/reset/`} rel="noreferrer" target="_blank">
              Forgot password?
            </a>
          </div>

          {error ? <p className={styles.error}>{error}</p> : null}

          <Button className={styles.primaryAction} disabled={isSubmitting} type="submit">
            {isSubmitting ? "Signing in..." : "Sign in"}
          </Button>

          <button className={styles.ssoButton} type="button">
            Continue with SSO
          </button>

          <p className={styles.backendHint}>
            Need backend/admin access?{" "}
            <a href={`${BACKEND_BASE_URL}/login/backend/`} rel="noreferrer" target="_blank">
              Open backend login
            </a>
          </p>
        </form>
      </section>
    </div>
  );
}
