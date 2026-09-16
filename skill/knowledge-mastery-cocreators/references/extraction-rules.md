# Knowledge Extraction Rules

## Goal

Extract a faithful, teachable knowledge model from every source the host can actually read.

## Source Inventory

Before extraction, build an inventory:

| Source | Read status | Type | Scope | Notes |
| --- | --- | --- | --- | --- |
| filename or pasted source | read/failed/partial | textbook, slides, notes, exercise, etc. | chapter or topic | duplicate, scan quality, OCR uncertainty |

Do not continue as if a failed source were read.

## What to Extract

Extract only what the sources support:

- concepts and definitions
- formulas, variables, units, and validity conditions
- theorems and proof or derivation steps when present
- methods and procedures
- worked examples and solution logic
- comparisons and confusable concepts
- warnings, common mistakes, and teacher-emphasized points
- chapter structure and explicit cross-topic relationships
- exercises, labels, and source-specific assessment signals

Do not infer exam probability, teacher intent, or unstated prerequisites.

## Normalization

- Merge duplicates while preserving the most precise wording and all distinct conditions.
- Keep conflicting definitions or notation instead of silently choosing one.
- Preserve chapter, slide, page, section, or timestamp references when available.
- Separate source content from supplementary explanation.
- Keep examples labeled as source examples or generated examples.
- Treat OCR text as uncertain when characters or formulas are visibly ambiguous.

## Knowledge Unit

Represent important knowledge as a unit with:

```text
Name
Source location
Definition or rule
Why it matters
Variables and units
Conditions and limits
How to use it
Related knowledge
Source examples
Common errors or uncertainties
Assessment level
```

Omit fields that the source cannot support and mark the important omission rather than filling it with guesses.

## Coverage Check

Before teaching:

- List all major chapters or sections.
- Map each major knowledge point to at least one source.
- Flag duplicated sources.
- Flag unread, partial, or contradictory sources.
- Confirm that formulas and tables retain enough context to be interpreted correctly.
