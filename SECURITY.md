# Security policy

CampusAI is a local single-user research application, not a public service. Bind API, UI and Ollama to loopback; no authentication or multi-user isolation is provided. Do not expose ports or ingest confidential student records. Treat source files and questions as untrusted.

Controls: checksum-pinned research downloads, host allowlists, no redirects for candidate acquisition, path containment, size and page caps, scheme/date/trust filtering, final response-boundary exact-quote and catalog-citation checks, bounded corrective attempts, plain-text UI rendering, metadata-only catalog endpoint and host-header validation. A matching quote does not establish relevance or policy correctness. Local manifests are trusted administrative input, not proof of authenticity; a user with filesystem access can alter code and catalog. PDF parsing is not sandboxed; malicious PDFs and resource exhaustion remain risks. Dependencies and model weights are not fully version-pinned. Do not expose untrusted upload endpoints.

Report issues through the repository's private vulnerability reporting feature if enabled, or contact the repository owner privately. Do not publish secrets, student records or exploit data in issues.

The security regression suite is newly added; the dependency audit is a point-in-time check, not a penetration test or proof of zero vulnerabilities.
