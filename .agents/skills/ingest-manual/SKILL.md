---
name: ingest-manual
description: Ingests appliance manuals (PDF, URL, or GitHub issue) into Homebox as inventory entities with attached manuals and generates quick-lookup markdown cheat sheets.
---

# Ingest Appliance Manual

Ingests appliance user and service manuals from local PDF files, URLs (Google Drive / web links), or GitHub issues (issues with attached PDF manuals or appliance titles), registers them in Homebox with attached PDF documents, and generates lightweight markdown cheat sheets in `appliances/` for rapid agent lookup.

## Guidelines

1. **Ingestion Trigger**:
   - Use whenever user provides a user manual, installation manual, or service guide for a home appliance (dryer, washer, oven, dishwasher, laminator, etc.) via local path, URL, or GitHub issue reference (e.g. `issue #6`).
2. **Execution**:
   - **From GitHub Issue**:
     ```bash
     # Preview extraction
     task manual:ingest-issue ISSUE="<issue_number>" DRY_RUN=1
     # Ingest and upload to Homebox
     task manual:ingest-issue ISSUE="<issue_number>"
     ```
   - **From File or URL**:
     ```bash
     # Preview extraction with dry-run
     task manual:ingest FILE="<path_or_url>" DRY_RUN=1
     # Ingest and upload to Homebox
     task manual:ingest FILE="<path_or_url>"
     ```
3. **GitHub Issue Workflow**:
   - If issue contains a PDF manual attachment (e.g. `https://github.com/user-attachments/files/.../*.pdf`), `task manual:ingest-issue ISSUE=<number>` automatically parses, downloads, extracts, and uploads the manual.
   - If issue contains only an appliance name without an attachment, search online for the official manual PDF, then run `task manual:ingest FILE="<url>"`.
   - After completing ingestion and verification, commit changes with `Fixes #<issue_number>` to close the issue automatically upon push (e.g., `git commit -m "feat(manual): ingest <appliance> manual (Fixes #<issue_number>)"`).
4. **Artifacts Produced**:
   - **Processed Manual**: Saved to `images/processed/<Slug>_Manual.pdf` (gitignored to prevent repository bloat).
   - **Homebox Entity**: Upserted via `hbctl item upsert --match-by model --match-by name --match-mode contains --on-match attach-only --attach <file>[=<remote_name>]` (creates with specs/model or attaches PDF manual to existing match). `create_homebox_entity()` automatically truncates long `description`/`notes` fields (`<= 250` chars) for Homebox compatibility and classifies uploaded manual PDFs as `type: "manual"` via `hbctl attachment update`. Link external manual/support URLs with `task homebox:attach-link` (`hbctl attachment add-link <id> <url> --type manual`).
   - **Quick Lookup Cheat Sheet**: Saved to `appliances/<slug>.md` containing specs, error codes, part numbers, and maintenance tips.
5. **Appliance Information Lookup**:
   - For fast lookups (error codes, specs, dimensions, replacement parts), read `appliances/<slug>.md` first.
   - Only retrieve/parse the full PDF manual when deep schematic or obscure troubleshooting details are not present in the cheat sheet.
6. **Document Parsing & Text Extraction**:
   - Extract text using `lit parse -q --no-ocr <path>` first for rapid direct digital text extraction.
   - `run_pdf_extraction()` automatically falls back to `lit`'s built-in OCR (`lit parse -q <path>`) when direct text is empty or trivial (`< 10` chars after stripping page headers like `--- Page 1 ---`).
   - **Vector/Foldout PDF Fallback**: If `pdfinfo` shows a giant single-page sheet (e.g., Adobe Illustrator brochure) or whole-page OCR scrambles multi-column text, render cropped panels with `pdftoppm -png -r 144` into scratch storage and read visually to verify exact specs and error codes.
7. **Parser Extensions, TDD & Verification**:
   - Follow repo TDD rule: add unit test(s) in `tests/test_ingest_manual.py` before adding appliance-specific parsing in `scripts/ingest_manual.py`.
   - After live ingestion, verify:
     1. `appliances/<slug>.md` contains the real Homebox Entity ID (not `dry-run-id`).
     2. `hbctl item get <id> --json --select id,name,fields,attachments` shows populated fields and `type: "manual"` on the PDF attachment.
     3. `task appliance:info TARGET="<slug>"`, `task appliance:error QUERY="<code_or_term>"`, and `task test` pass.
   - **Mid-flight Failure Recovery**: If `hbctl item upsert` fails after creating a partial item, run `hbctl search "<name>"` before retrying and upload/update directly on the existing ID to avoid duplicates.
