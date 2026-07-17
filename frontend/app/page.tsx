import Link from "next/link";

export default function HomePage() {
  return (
    <main style={{ padding: "4rem 1.5rem", maxWidth: 980, margin: "0 auto" }}>
      <section className="panel hero">
        <div>
          <h1>AtlasDesk v2</h1>
          <p>API-first ticket platform focused on tenant isolation, RBAC, automation, and SLA intelligence.</p>
        </div>
        <Link href="/login" className="btn">
          Open Workspace
        </Link>
      </section>
      <section className="panel" style={{ marginTop: "1rem" }}>
        <div className="kpis">
          <div className="kpi">
            <h3>1000+</h3>
            <p>Target organizations</p>
          </div>
          <div className="kpi">
            <h3>100M+</h3>
            <p>Ticket scale objective</p>
          </div>
          <div className="kpi">
            <h3>v2 API</h3>
            <p>JWT + refresh rotation</p>
          </div>
          <div className="kpi">
            <h3>Realtime</h3>
            <p>WebSocket event baseline</p>
          </div>
        </div>
      </section>
    </main>
  );
}
