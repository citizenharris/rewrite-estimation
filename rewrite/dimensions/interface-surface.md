# Interface surface

## What it measures

The size and shape of the system's contract with the outside world: inbound HTTP APIs, outbound HTTP clients, message
queues, databases, blob stores, caches, mail and SMS gateways, search clients, schedulers, webhooks, auth providers, and
internal service-to-service calls. Each touchpoint is a contract the rewrite must replicate or migrate.

## Why it drives cost

Every integration carries its own migration plan: authentication model, retry and idempotency semantics, contract
version, and SLA. Cloud managed-service features (DynamoDB GSI patterns, SQS FIFO queues, Cosmos partition keys, S3
Select, EventBridge rules, Step Functions, Azure Durable Functions) rarely port one-to-one across providers.
Undocumented integrations - a cron from another box, an outbound webhook, a file drop into a shared bucket - are scope
landmines that surface mid-rewrite.

## What to look for

- HTTP clients: `axios`, `fetch`, `requests`, `httpx`, `RestTemplate`, `Feign`, `HttpClient`, and similar. Outbound
  surface.
- Cloud SDK imports, fingerprinted per provider:
  - AWS: `boto3`, `aws-sdk`, `@aws-sdk/*`
  - Azure: `azure.*`, `@azure/*`
  - GCP: `google.cloud`, `@google-cloud/*`
  - Note the _spread_ (concentrated or scattered) and _which services_ (e.g. S3 vs DynamoDB vs Lambda vs SQS).
- Message broker clients: Kafka, RabbitMQ, SQS, Service Bus, Pub/Sub.
- Cache clients: Redis, Memcached.
- Object storage clients: S3, Azure Blob, GCS.
- Mail, SMS, and notification clients: SendGrid, SES, Twilio.
- Search clients: Elasticsearch, OpenSearch, Algolia.
- Auth integrations: OIDC libraries, Auth0, Okta, Cognito.
- Inbound webhook endpoints and outbound webhook callers.
- Scheduled jobs, cron annotations, Lambda triggers.
- Server-rendered HTML versus JSON APIs - affects client-side rewrite scope.

## Manual investigations and client questions

- Full inbound and outbound integration inventory: who calls us, and who do we call? Cross-check the dev team's answer
  with the ops team's.
- Integrations the dev team does not know about - ops or finance often hold these.
- SLA or contractual obligations attached to any external interface.
- Auth flows: user, service, federation, MFA, machine identity.
- Managed-service lock-in features in active use (see the SDK list above). Each is a migration sub-project.
- Region constraints, data-residency rules, sovereignty obligations.
- Third-party API versions used and their EOL roadmap.
- Cost profile of current integrations - does the rewrite need to preserve the cost envelope, or is the client willing
  to absorb a change?

## Pipeline shortcuts

If available, these accelerate the evidence-gathering above:

- TDD pipeline: `code-extensibility/api-quality` (own-surface only - partial).
- TDD pipeline: `code-security/dependency-vulnerabilities` (peripheral signal - which clients live in deps).
- `rewrite-risk` pillar: `integration-surface` (primary signal - cloud SDK inventory, external dependencies, inbound
  endpoints, vendor lock-in features).

## Verdict rubric

- **🟢 contained.** Small, documented integration set; portable libraries; no managed-service lock-in features in active
  use.
- **🟡 guarded.** Moderate count; some cloud-managed features used; inventory documented; replication plan plausible.
- **🔴 open-ended.** Sprawl across many integrations, heavy lock-in features, and some integrations known only to ops.
  Each becomes its own mini-project.
- **⚪ blind.** No integration inventory shared; ops team unavailable; SDK fingerprint alone is insufficient.
