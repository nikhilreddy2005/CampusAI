# Independent review handoff

The 200 draft questions are not independently approved. The automatic retrieval evidence suggestions are not gold. Reviewers should use the pinned research catalog, read the cited original page and surrounding clauses, decide answerability, and write a concise answer in their own words. Review the full relevant document before marking a case unanswerable. Do not infer current legal applicability from a dated research snapshot.

Copy data/sources/independent-review-template.json into ignored data/private/ and add a record per reviewed question. Fields: id (draft ID), reviewer (local reviewer identifier), independent_review_attested (true only when actually independently reviewed), decision (answerable/unanswerable), gold_answer (reviewed answer or null), reason (required for unanswerable), evidence (list of chunk_id, document_id, version, page and exact quote). Review source amendments separately.

Run scripts/annotate_questions.py to generate the metadata queue, then scripts/validate_reviews.py data/private/reviews.json using the research database (CAMPUSAI_DB=.local/research.sqlite3). Validation checks quote and metadata provenance and counts outstanding records. It cannot verify reviewer independence or answer entailment. Do not treat a passing structural check as academic certification. No reviewer names or answers are uploaded automatically.
