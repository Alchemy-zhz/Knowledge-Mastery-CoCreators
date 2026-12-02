# Quality Rules

Apply this gate before delivering substantial teaching, review, or assessment output.

## Source Integrity

- Every course claim must be supported by a read source.
- Supplementary knowledge must be labeled.
- Missing or ambiguous content must be labeled.
- Generated examples must not be presented as teacher or textbook examples.
- No fabricated exam scope, emphasis, grading rule, or instructor statement.

## Coverage

- Declare any source that was not read.
- Cover the requested chapters and material present in the sources.
- Preserve meaningful conditions, exceptions, units, notation, and examples.
- Distinguish source conflicts from true synthesis.

## Teaching Quality

- Explain what a concept is, why it matters, when it applies, and how it is used.
- Connect prerequisites, current knowledge, and later applications.
- Compare concepts that are easy to confuse.
- State common errors and how to detect them.
- Avoid unexplained abbreviation or shorthand.

## Assessment Quality

- Include recall, understanding, application, and synthesis.
- Derive questions from the source coverage.
- Do not publish answers before learner responses unless explicitly requested.
- Grade with evidence from the learner's answer.
- Diagnose the knowledge point and error type, not only the question result.
- Trigger targeted repair and reassessment when mastery is weak.

## Output Quality

- Use stable Markdown headings and tables.
- Render every mathematical expression with `$...$` for inline math or `$$...$$` for display math. Never emit bare LaTeX or place a formula in a code span or code block in the final artifact.
- Preserve the learner's language unless requested otherwise.
- Keep the final artifact usable without requiring the original chat context.
- Include a mastery checklist and clearly marked unresolved gaps.

## Final Checklist

```text
[ ] All required sources are read, or failures are disclosed
[ ] Source content and supplementary explanation are separated
[ ] Definitions, formulas, conditions, examples, and warnings are covered
[ ] Knowledge structure and connections are explicit
[ ] Four assessment levels are represented
[ ] Mathematical expressions use renderable Markdown delimiters
[ ] Weak points lead to repair and reassessment
[ ] No invented course or exam facts remain
```
