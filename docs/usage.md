# Usage

## What to Provide

Provide the agent with:

- one or more course sources it can actually read
- course name when known
- chapter, topic, or exam scope
- normal mastery or rapid catch-up mode
- current understanding and desired outcome

Recommended request:

```text
Use Knowledge-Mastery-CoCreators for this course.

Course:
Scope:
Mode: normal mastery / rapid catch-up
Goal:
Current understanding:
Preferred output: interactive tutoring / saved guide / assessment

Sources:
- ...
```

If the request is in Chinese, the skill responds in Chinese unless requested otherwise.

## Invocation

| Agent | Typical invocation |
| --- | --- |
| Generic | Load or paste `SKILL.md`, then make the learning request. |
| Codex | `$knowledge-mastery-cocreators` or automatic matching |
| Claude Code | `/knowledge-mastery-cocreators` or automatic matching |
| Gemini CLI | Automatic activation after discovery; inspect with `/skills list` |
| Cursor | `/knowledge-mastery-cocreators` in Agent chat or automatic application |

## File Support

The workflow is designed for:

- PDF
- PPT / PPTX
- DOC / DOCX
- Markdown
- TXT
- pasted or OCR-extracted text

Actual binary parsing depends on the agent host. A file name is not evidence that its contents were read.

If a file cannot be parsed, provide one of these:

- extracted text
- Markdown or TXT conversion
- OCR output
- a host-provided document tool

The skill is required to disclose unread or partial sources.

## Learning Flow

```text
Course sources
      |
      v
Source inventory and capability check
      |
      v
Knowledge extraction
      |
      v
Knowledge structure
      |
      v
Phase 1: Self Study
      |
      v
Phase 2: Review
      |
      v
Phase 3: Assessment
      |
      v
Gap diagnosis and repair
      |
      +-------> reassess
```

## Interactive Assessment

The default assessment mode withholds answers:

1. The agent asks questions across recall, understanding, application, and synthesis.
2. The learner answers.
3. The agent grades with evidence.
4. The agent identifies the underlying weak knowledge point.
5. The agent re-explains, gives a simpler example, and asks a new check.

Ask for direct answers only when you do not want an interactive assessment:

```text
Provide the questions and answers together.
```

## Saved Guide

Request:

```text
Create a complete saved review guide after the teaching and assessment plan.
```

The default artifact includes:

- source coverage
- whole-course knowledge map
- chapter relationships
- core knowledge, formulas, and conditions
- confusing concepts and common errors
- review route
- four-level assessment blueprint
- mastery ledger and unresolved gaps

See [sample-output.md](../examples/sample-output.md) for a compact example.
