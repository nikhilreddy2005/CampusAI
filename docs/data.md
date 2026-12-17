# Corpus governance

Initial scope: KTU B.Tech CSE 2019/2024 schemes. Collect official regulations, circulars, curriculum, syllabus, academic calendar, examination rules and notices. Start with 5–10 manually reviewed documents and expand toward 200. Do not publish personal records or copyrighted documents without permission.

Copy data/demo/manifest.json into data/private/ and adapt it. Each entry requires a stable logical id, version, title, path relative to the manifest, status, scheme, effective_from and optionally semester and effective_to (exclusive). Verified entries additionally require an official ktu.edu.in HTTPS source_url, reviewed_by and sha256. Compute checksums using Get-FileHash -Algorithm SHA256 or Python hashlib. This is a manual attestation, not cryptographic proof of authenticity.

Scanned PDFs require OCR before ingestion. Inspect tables and extracted text. Ingestion replaces the entire catalog atomically after validation. Stop the API before ingestion and restart afterward. Unverified documents are excluded from both query modes. Demo mode is explicitly fictional. Do not commit private data or student information.
