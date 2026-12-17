# Evaluation

Run README commands for synthetic retrieval and end-to-end metrics. Seven examples cover scope, historical dates, unknown topics and abstention. Recall@5 and MRR omit negative cases. Generation metrics report abstention correctness, answer substring match, citation-document precision and latency. These are proxies, not human correctness or faithfulness judgments.

Target 200 real benchmark questions annotated with scheme, semester, date, document IDs, version, page, answer and abstention label. Include conflicting notices, outdated rules, prompt injection, ambiguous questions and multi-document queries. Split by document family into development and held-out test sets. Tune only on development data; compare dense-only, BM25-only, hybrid and reranking ablations. Add human entailment and citation completeness labels and report p50/p95 latency, hardware, model and cost. Do not claim measured performance before running the evaluation.

Current status: synthetic fixtures and unit tests supplied; real-domain benchmark not yet collected or executed.
