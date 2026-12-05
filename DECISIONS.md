# Decisions

## D-001 — Grid and input
Default grid 20×20; configurable square sizes (15×15 and 25×25 supported). Each topic block contains exactly 15 words by default or 20 when configured. One UTF-8 text file may contain multiple topic blocks. ASCII remains the default alphabet. Spaces and hyphens are removed for placement while word labels are retained.

## D-002 — Placement
Eight compass directions; intersections allowed only for matching letters. Deterministic seeds and unique occurrences of target words are required.

## D-003 — Quality gate
Only accept puzzles meeting the configurable minimum quality score (default 80/100). Score components and thresholds require empirical calibration. Difficulty (0–100 and four categories) is informational only.

## D-004 — Persistence and export
SQLite stores puzzles, placements, topics, instructions, quality metrics and difficulty. PDF export reads persisted records. US Letter 8.5×11 in; one puzzle per page and up to four solutions per page in a 2×2 layout with translucent rounded answer paths.

## D-005 — Tooling
Python 3.12 and uv for project and dependency management. The core uses the Python standard library. ReportLab handles PDF export. pytest and Ruff support automated testing and code quality checks. No Conda requirement.

## D-006 — Quality engine v1
Quality is calculated from placed word cells independently of filler letters. Weighted components: 4×4 spatial entropy 35%, direction entropy 25%, region coverage 20%, moderate intersections 10% and word-midpoint centroid balance 10%. Candidate selection maximizes score over deterministic seeds; no candidate below the configured minimum is accepted. Scores are heuristic and require print-sample calibration. Difficulty is independent of quality. Unicode support does not change the scoring formulas or metric version.

## D-007 — Batch generation
Support 15-word and 20-word puzzles through the configured word count. Skip topics that fail candidate generation or the quality gate and report failures in a batch summary. Input validation errors are separate from generation failures and may stop the batch before generation starts.

## D-008 — Opt-in multilingual support
Use `--alphabet latin-unicode` for Latin-script Unicode puzzles. Keep `ascii` as the default and preserve existing CLI arguments, input validation and seeded generation behavior. Non-Latin scripts, automatic translation and language detection are outside the current scope.

## D-009 — Word representation and normalization
Use an immutable `WordEntry` with `display_text`, `grid_text` and optional `language`. Preserve the existing `Topic.words` interface and store multilingual entries separately. Apply NFC normalization and uppercase conversion to grid words, including Turkish and Azerbaijani dotted and dotless I handling when the language is specified. Remove internal spaces, hyphens and straight or curly apostrophes for placement. Display text retains spelling, case and punctuation after NFC normalization. Grid cells represent individual Latin letters rather than arbitrary grapheme clusters.

## D-010 — Dynamic filler alphabet and vocabulary validation
Build the Unicode filler alphabet from the sorted union of ASCII A–Z and the normalized target letters. Keep the legacy ASCII filler alphabet unchanged. Unicode words must contain at least three letters and fit the grid. Reject normalized duplicates, palindromes and forward or reverse substring conflicts before candidate generation. Preserve the existing ASCII minimum length of two and its validation behavior. Distinct diacritics remain distinct characters.

## D-011 — Database schema and identity
Schema version 2 adds `alphabet` and `entries_json` to the existing puzzle table. Legacy rows default to `ascii` and an empty entry list. Preserve existing IDs, hashes and puzzle data. Include multilingual metadata in new Unicode puzzle identities. Migration is additive and repeatable; unsupported schema versions are rejected. Back up existing databases before migration. Compatibility with older application versions after migration is not guaranteed.

## D-012 — Unicode PDF export
Require a caller-supplied TrueType font for Unicode PDF export and validate glyph coverage. Render native characters in puzzle and solution grids. Use display text and optional language labels in word lists. Adapt column layout and font size to fit the available space. Retain the existing ASCII fonts and layout without requiring an external font. Do not bundle font files.

## D-013 — Regression and release validation
Protect legacy behavior with seeded exact-output regression tests alongside parser, generator, quality, persistence and CLI tests. Cover Unicode metadata round trips and PDF text extraction. Font-dependent tests use `WORD_SEARCH_TEST_FONT` and may be skipped when no compatible font is configured. Use independent synthetic fixtures in the repository. Review PDF layouts and verify existing database migrations before release; passing automated tests alone does not establish print readiness or compatibility with every historical input.
