# Required External Dependencies and Ownership

These capabilities must be provisioned outside source code to complete the reset program safely.

## Mandatory for Stage 0-4

1. PostgreSQL production cluster
   - Owner: Infra
   - Delivery deadline: Before tenant cutover testing (Stage 1-2)
2. Redis production cluster
   - Owner: Infra
   - Delivery deadline: Before async automation testing (Stage 5)
3. Object storage (S3-compatible)
   - Owner: Infra
   - Delivery deadline: Before attachment migration in ticket workflows
4. Domain and TLS
   - Owner: Infra
   - Delivery deadline: Before production Next.js and API routing
5. Secrets and key management
   - Owner: Security + Infra
   - Delivery deadline: Before auth hardening production rollout

## Mandatory for Stage 5-8

1. Monitoring and alerting stack (Sentry + Prometheus/Grafana)
   - Owner: Infra
   - Delivery deadline: Before Stage 7 security/observability gates
2. SMTP/transactional email provider
   - Owner: Product + Infra
   - Delivery deadline: Before notification and escalation automation release
3. OAuth/integration developer apps (Slack and others)
   - Owner: Integrations Team
   - Delivery deadline: Before Stage 6 integration launch
4. Compliance/legal policy pack
   - Owner: Legal + Security
   - Delivery deadline: Before enterprise onboarding after cutover

## Strong Recommendations

1. Penetration testing and threat-model review before hard cutover.
2. Disaster recovery runbooks with successful restore drill.
3. Incident response and on-call rotation readiness.
4. Optional analytics warehouse for post-cutover growth workloads.
