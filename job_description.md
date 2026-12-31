# Job Description

## Position

**Senior Backend Engineer (Platform & Payments Services)**

We are hiring a Senior Backend Engineer to design, scale, and operate reliable server-side services and APIs that power high-volume transactional workflows (such as settlement, reconciliation, billing, and logistics tracking). This role owns services end to end—from relational schema design and asynchronous event processing to containerized deployment and production operations.

## Responsibilities

- Design, build, and maintain production backend services and REST APIs in Python handling high daily request or transaction volumes.
- Model, partition, index, and optimize PostgreSQL schemas and batch/nightly jobs to sustain low latency and control storage costs.
- Build and operate event-driven pipelines using message brokers to replace brittle polling and coordinate distributed microservices reliably.
- Package, deploy, and operate services with Docker and Kubernetes on cloud infrastructure, maintaining safe rollouts, monitoring, and backup/retention workflows.
- Implement safeguards for financial and operational correctness (such as idempotency keys, retries, distributed locking, and automated unit, integration, or contract tests).
- Participate in production on-call rotations, write operational runbooks, collaborate with cross-functional teams (e.g., finance, compliance, or operations) on data rules, and mentor junior engineers through code reviews and design discussions.

## Must-Have Requirements

Every item below must be explicitly verifiable from the candidate's CV (do not credit unstated tools or subjective traits):

1. **4+ years of full-time backend engineering experience:** At least four years of professional, non-internship experience building and maintaining production backend services or APIs (overlapping roles are not double-counted; dates ending in "present" / "Hiện tại" are evaluated as of December 2026).
2. **Production Python backend development:** Documented work experience building server-side applications or APIs with Python using a web/API framework (e.g., FastAPI, Django, or Flask). Scripting solely for infrastructure automation, analytics, or notebooks does not satisfy this requirement.
3. **PostgreSQL in production:** Hands-on experience designing schemas, writing queries, partitioning tables, optimizing indexes, or tuning performance for PostgreSQL in a production service.
4. **Event-driven messaging with Kafka:** Documented production experience using Apache Kafka (or an equivalent distributed message broker) to handle asynchronous workflows or cross-service event communication.
5. **Docker and Kubernetes:** Practical experience containerizing backend applications with Docker and deploying or operating services on Kubernetes in production.
6. **Public cloud platform experience:** Production experience deploying or running backend workloads on at least one major public cloud provider (AWS or Google Cloud).

## Nice to Have

The following items are not disqualifiers, but strengthen a candidate's ranking when explicitly documented on the CV:

- Production caching with **Redis** (e.g., response-time optimization, hot-path caching, or state storage).
- Infrastructure as Code with **Terraform** and observability tooling (**Prometheus**, **Grafana**, or **OpenTelemetry**).
- Experience with **payment, settlement, reconciliation, ledger, or high-volume transactional domains**, including idempotency mechanisms, distributed locking, or compliance/data-retention automation.
- Production backend experience in an additional compiled or JVM language such as **Go** or **Java** (e.g., Spring Boot).
- Documented **automated testing** practices (unit, integration, or contract testing) and **on-call operations** (rotations, runbooks, or load testing).
- Evidence of **technical leadership or mentoring** (e.g., leading engineers, running code reviews, interviewing, or promoting junior developers).
- Relevant cloud or Kubernetes certifications (e.g., **AWS Certified Solutions Architect**, **CKAD**, **CKA**, or **CKS**).

## Ranking Rules

1. **Evidence-only rule:** Score strictly from text explicitly printed on the CV. Do not infer proficiency, assume unstated technologies, or evaluate subjective soft traits (e.g., attitude, passion, or cultural fit).
2. **Criterion status:** Evaluate each of the 6 must-have requirements and each nice-to-have item as one of:
   - `met` — clearly demonstrated in a professional role or production system on the CV.
   - `partial` — adjacent, limited, or ambiguous evidence (e.g., internship/personal-project only, scripting rather than API development, or missing timeframe details).
   - `missing` — not supported by the CV.
3. **Tier classification (by must-have count):**
   - **Shortlist:** 6/6 must-have requirements marked `met`.
   - **Secondary / Consider:** 3–5 must-have requirements marked `met` (or strong adjacent engineering profiles worth manual review if the shortlist pool is small).
   - **Not shortlisted:** 0–2 must-have requirements marked `met`.
4. **Strict ordering (tie-breaking cascade):**
   1. Number of must-have requirements marked `met` (higher first).
   2. If tied: number of must-have requirements marked `partial` (higher first).
   3. If tied: number of nice-to-have items explicitly marked `met` (higher first).
   4. If tied: total years of relevant full-time backend engineering experience calculated from printed dates up to December 2026 without double-counting overlaps (higher first).
   5. If still tied: presence of quantified production impact (e.g., latency/runtime reductions, throughput/request volume, incident reductions, or cost savings) documented in work experience bullets.
