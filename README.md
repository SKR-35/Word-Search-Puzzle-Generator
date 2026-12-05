![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=blue)
![Database](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![PDF](https://img.shields.io/badge/PDF-ReportLab-CC0000)
[![CI](https://img.shields.io/github/actions/workflow/status/SKR-35/Word-Search-Puzzle-Generator/ci.yml?branch=master&label=CI&logo=githubactions&logoColor=white)](https://github.com/SKR-35/Word-Search-Puzzle-Generator/actions/workflows/ci.yml)


# Word Search Puzzle Generator

**Generate reproducible, quality-scored word search puzzles from themed word lists.**

A Python command-line tool for creating word search grids, evaluating placement quality, storing puzzles in SQLite and exporting printable puzzle and solution PDFs. Supply one or more topics in a text file; the generator handles placement, validation, scoring and export.

## Features

- **Eight search directions:** horizontal, vertical and diagonal, forwards or backwards.
- **Configurable square grids:** 15 × 15, 20 × 20 (default) or 25 × 25.
- **Multiple topics per input:** one puzzle per topic, with a configurable word count (15 by default; 20 also supported).
- **Fault-tolerant batch generation:** skip topics that fail generation or quality checks, continue processing remaining topics and report failures in a final batch summary.
- **Multilingual support:** opt-in Latin Unicode alphabets with native characters and optional language labels.
- **Deterministic generation:** a seed makes candidate generation reproducible.
- **Quality-gated selection:** evaluate multiple candidates and reject results below a configurable threshold.
- **Placement diagnostics:** spatial entropy, direction diversity, spatial coverage, intersection quality and placement balance.
- **Informational difficulty estimates:** a 0–100 rating and four difficulty categories, separate from placement quality.
- **SQLite persistence:** retain grids, word placements, instructions, quality metrics and solution data; avoid duplicate records.
- **PDF export:** one puzzle per US Letter page and up to four highlighted solutions per page.

## Quick start

Requires **Python 3.12** and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```powershell
uv sync
uv run word-search examples/input.txt --size 20 --seed 42 --min-quality 80 --candidates 100
```

This generates terminal previews without writing to the database.

To persist puzzles and export PDFs:

```powershell
uv run word-search examples/input.txt --size 20 --seed 42 --min-quality 80 --candidates 100 --db data/puzzles.db --pdf-dir output
```

### Generating 20-word puzzles

For denser word search puzzles, increase the number of words per topic:

```powershell
uv run word-search examples/input.txt --size 20 --words-per-topic 20 --seed 42 --min-quality 80 --candidates 300 --db data/puzzles.db --pdf-dir output
```

Generated files:

```text
data/puzzles.db
output/word-search-puzzles.pdf
output/word-search-solutions.pdf
```

The PDF export reads the saved puzzle records, so the exported solutions correspond to the persisted grids. Re-running identical generation inputs reuses existing records instead of inserting duplicates.

## Input format

Create a UTF-8 text file with a `topic:` heading followed by exactly 15 words or phrases by default. Use `--words-per-topic 20` for 20-word puzzles. All topics in the same input file must contain the configured number of words. Repeat the block to generate additional puzzles.

```text
topic: Ancient Greek Philosophy
SOCRATES
PLATO
ARISTOTLE
LOGOS
ETHICS
VIRTUE
REASON
DIALECTIC
ACADEMY
STOICISM
ATOMISM
COSMOS
SOPHIST
EPISTEME
METAPHYSICS

topic: Existentialism
SARTRE
CAMUS
KIERKEGAARD
FREEDOM
ABSURD
EXISTENCE
ESSENCE
CHOICE
ANGST
AUTHENTICITY
DESPAIR
ALIENATION
NOTHINGNESS
SUBJECTIVITY
RESPONSIBILITY
```

Blank lines and `#` comments are supported. The default mode uses the English alphabet (`A–Z`). Spaces and hyphens are removed for placement while word labels are retained for display and storage. Input is validated before generation.

### Multilingual puzzles

Use `--alphabet latin-unicode` to enable Latin-script Unicode words. Each word may include an optional language label in parentheses. For example, save the following independent sample as `multilingual.txt`:

```text
topic: Sample vocabulary
BÜCHER (German)
PŁOT (Polish)
ÉTOILE (French)
ÑANDÚ (Spanish)
JARDIM (Portuguese)
KÖPRÜ (Turkish)
VÄDER (Swedish)
HŮLKA (Czech)
MĖLYNAS (Lithuanian)
LJÓS (Icelandic)
FJÄRIL (Swedish)
PAPĪRS (Latvian)
PAG-ASA (Tagalog)
CẦU VỒNG (Vietnamese)
CÂNTEC (Romanian)
```

```powershell
uv run word-search multilingual.txt --alphabet latin-unicode --db data/multilingual.db --pdf-dir output/multilingual --unicode-font "C:\Windows\Fonts\arial.ttf"
```

Replace the font path with a compatible TrueType font installed on your system. Unicode PDF export requires a database and a font covering all required characters. Preview-only generation does not require a font.

Unicode mode applies NFC normalization and removes internal spaces, hyphens and straight or curly apostrophes from grid words. Display labels retain their spelling and punctuation. Normalized words must contain at least three letters and fit the grid. Duplicate words, palindromes and forward or reverse substring conflicts are rejected before generation. Non-Latin scripts and combining sequences that cannot be represented as individual Latin letters after NFC normalization are not supported.

## Command-line options

| Option | Purpose | Default |
| --- | --- | --- |
| `input` | Path to the themed word-list file | Required |
| `--size` | Square grid dimension | `20` |
| `--words-per-topic` | Required number of words per topic (15 or 20 supported) | `15` |
| `--seed` | Seed for reproducible generation | `42` |
| `--min-quality` | Minimum accepted placement-quality score (0–100) | `80` |
| `--candidates` | Number of candidate boards to evaluate | `100` |
| `--db` | SQLite database path; enables persistence | Preview only |
| `--pdf-dir` | Directory for puzzle and solution PDFs; requires `--db` | Disabled |
| `--alphabet` | `ascii` or `latin-unicode` | `ascii` |
| `--unicode-font` | TrueType font path required for Unicode PDF export | None |

Example using a smaller grid:

```powershell
uv run word-search examples/input.txt --size 15 --seed 123 --candidates 200
```

If a topic cannot produce a valid puzzle meeting the quality threshold, it is skipped rather than silently accepting a lower-quality result. Batch processing continues with the remaining topics.

At the end of execution, a batch summary reports the total number of topics, successful generations and failed generations, including failure reasons.

Some word lists may be infeasible for a given grid size or quality threshold. Increasing `--candidates`, adjusting the word list or selecting a larger grid may improve generation success.

## How quality evaluation works

Each valid candidate receives a **placement-quality score from 0 to 100**, based on five weighted components:

| Component | Weight | What it measures |
| --- | ---: | --- |
| Spatial entropy | 35% | Distribution of placed word cells across board regions |
| Direction diversity | 25% | Variety of placement directions |
| Spatial coverage | 20% | Use of different areas of the grid |
| Intersection quality | 10% | Shared letters across words |
| Placement balance | 10% | Concentration and positional balance |

The generator selects the highest-scoring valid candidate from its search and applies the minimum-quality gate. **Quality scores and difficulty ratings are heuristics**, not validated measures of human solving time or guaranteed visual appeal. Review print samples before publication.

## Data and exports

SQLite stores the generated grid and enough metadata to recover its solution without regenerating it: topic, original words, placements and directions, quality components, instructions and difficulty information. Duplicate detection helps prevent identical puzzles from being stored repeatedly.

Schema version 2 adds alphabet and word metadata to existing databases without replacing saved puzzles. Back up existing databases before opening them with the updated application. Older application versions may not support the migrated schema.

PDF export produces:

- **Puzzle pages:** one grid per US Letter (8.5 × 11 in) page, with topic, instructions and a word list.
- **Solution pages:** up to four grids per page, with highlighted answer paths.

PDF layout is intended for printable review; final print-production compliance, margins and proofing remain the responsibility of the publishing workflow.

## Development

Run the automated checks:

```powershell
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
```

Unicode PDF tests require a compatible TrueType font. Set `WORD_SEARCH_TEST_FONT` to its path before running pytest to include font-dependent tests.

The implementation separates parsing, puzzle generation, quality evaluation, database persistence and PDF rendering into focused modules under `src/word_search_generator/`.