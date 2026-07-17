"use client";

import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiRequest } from "@/lib/api";
import { getAccessToken, setSession } from "@/lib/session";

type LoginResponse = {
      data: {
        access_token: string;
        user: {
          id: number;
          email: string;
          role: string;
          organization_id: number;
        };
      };
};

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  useEffect(() => {
    if (getAccessToken()) {
      router.replace("/tickets");
    }
  }, [router]);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");

    try {
      const response = await apiRequest<LoginResponse>("/auth/login/", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      setSession(response.data.access_token, response.data.user);
      router.push("/tickets");
    } catch (err: any) {
      setError(err.message || "Login failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{ maxWidth: 420, margin: "4rem auto", padding: "0 1rem" }}>
      <div className="panel">
        <h2>Sign in to AtlasDesk</h2>
        <p className="muted">Use your organization email and password for the v2 workspace.</p>
        <form onSubmit={onSubmit} className="grid" style={{ marginTop: "1rem" }}>
          <input
            placeholder="Email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <input
            placeholder="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          <button className="btn" type="submit" disabled={loading}>
            {loading ? "Signing in..." : "Sign in"}
          </button>
          {error ? <span className="error">{error}</span> : null}
        </form>
      </div>
    </main>
  );
}
