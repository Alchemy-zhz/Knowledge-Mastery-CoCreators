# Source Traceability

## Purpose

Traceability lets the learner verify where course claims came from and prevents model knowledge from being mistaken for course knowledge.

## Minimum Labels

Use these labels consistently:

- `[Source]`: directly supported by a learner-provided source.
- `[Supplementary explanation]`: general knowledge added to improve understanding.
- `[Not specified in the source]`: a requested fact is absent.
- `[Source may be incomplete]`: readable material appears truncated or contradictory.
- `[Generated example]`: an example created by the agent, not found in the source.
- `[OCR uncertainty]`: extracted text may have changed symbols or wording.

## Location References

When available, cite:

- file name
- chapter and section
- page or slide number
- exercise number
- timestamp for transcripts
- heading name for Markdown or pasted text

Use the smallest useful location reference. If page numbers are unavailable, say so rather than inventing them.

## Combining Sources

When one knowledge point appears in several files:

1. Keep one merged explanation.
2. Record all supporting source locations.
3. Preserve conditions or notation that differ.
4. If sources conflict, present the conflict and do not silently overwrite one version.

## Assessment Traceability

Each assessment item should internally map to:

```text
Knowledge point:
Source location:
Assessment level:
Expected evidence of mastery:
```

Do not show expected answers to the learner before response unless answers were requested.

## Final Artifact

A saved guide should include a source list or a short methodology note stating:

- which files or pasted sources were used
- which sources failed to parse
- whether OCR or conversion was used
- that supplementary explanations are labeled
