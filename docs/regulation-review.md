# Academic regulation source review (2026-12-17)

This review does not promote any source to verified status. The original-byte acquisition and current-applicability checks remain distinct.

| Source | What was actually checked | Remaining checks |
|---|---|---|
| [2019 regulation, Government Engineering College Palakkad](https://gecskp.ac.in/pdf/KTU_b.tech_regulation_2019.pdf) | Indexed document identifies the 2019 intake and its baseline academic framework. PDF page 7 was visually inspected and confirms clause R6.6 on ordinary exam attendance eligibility and R6.10 on graduation conditions. | Official university-origin file, byte checksum, amendment and exception review. |
| [2024 regulation, Sarabhai Institute](https://sist.ac.in/documents/btech-regulations-2024-scheme.pdf#page=43) | Indexed PDF text identifies R10.1 on activity-credit requirements and R11.1 on degree eligibility. | Original university file, effective dates, revised orders, visual check; screenshot unavailable. |
| [2024 regulation, CET mechanical department](https://me.cet.ac.in/downloads/26-09-2025/B.Tech%20Academic%20Regulations%20KTU%202024%20Scheme.pdf#page=52) | Indexed text identifies R15.8 on minor credits and subsequent conditions. | Original file and version, visual check; screenshot unavailable. |
| [KTU activity rules](https://app.ktu.edu.in/downloads/Rules_For_Assigning_Student_Activity_Points.pdf#page=2) | Official-domain indexed PDF lists a legacy 100-point framework, unlike the 2024 regulation's 120-point framework. | Cohort and effective date are unclear; visual check unavailable. Do not assign this file to both schemes. |

The regulation source texts themselves say rules are subject to modification. A government-college mirror or official-domain link alone is not proof that its rules are currently applicable. Academic promotion, eligibility, honours, minor and activity-point rules may have subsequent modifications. Do not merge the versions indiscriminately.

The new acquisition audit attempts four public PDFs, records network and parse failures, computes SHA-256 for acquired bytes, and locates possible clause pages. No document contents are redistributed, and no source is automatically promoted. The workflow is a technical audit, not a claim of university approval. Obtain the authoritative files and amendments from https://ktu.edu.in/academics/scheme or the university academic office (https://www.ktu.edu.in/menu/contactus); review exact versions and populate the private manifest before using verified mode.

Source links are recorded for provenance. Indexed text and one successful page screenshot were accessible, but direct PDF downloads from the interactive research environment failed and the local execution container has no network DNS access. No fabricated checksums or effective dates are recorded.

## Observed acquisition and amendment follow-up
Run https://github.com/nikhilreddy2005/CampusAI/actions/runs/50100406903 actually downloaded all four candidates and extracted text. The observed SHA-256 hashes and page counts are in data/research/acquisition-lock.json. The two 2024 mirrors differ in bytes and page counts (72 versus 73); this is not proof of a substantive rule difference or equivalence. The official-domain activity rules have unresolved cohort applicability and remain excluded.

Reviewed indexed text of university orders 15/2022/KTU (Honours) and 2146/2024/KTU (MOOC approval). Both are institutional copies; screenshot access failed. A reported 2025–26 progression waiver further demonstrates the need to establish applicable amendments. See data/research/amendments.json. The 19 annotated benchmark questions ask about specific copies and clauses, not current student eligibility. Their page candidates are notes, not currently scored page-level gold labels. New research mode ingests exact byte-pinned full PDFs without promoting them to verified status. Its one-day observation scope is not a legal effective date. No university PDFs are published in this repo.
