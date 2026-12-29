# AI usage

## What AI did

| Tool | Used for |
|---|---|
| Claude Code (Anthropic Claude agents) | The plans, code, tests, synthetic resumes, labels, questions, tuning, error analysis and documents, including this file. Other Claude agents reviewed the work. |
| Gemini API (`gemini-3.5-flash-lite`, `gemini-embedding-2`) | Part of the system itself: extraction, transcription of scans, answers and embeddings. |

The human set the requirements and constraints, such as using the free Gemini tier. No human labelled the data or
reviewed the labels (`labels/PROVENANCE.md`).

## Key prompts (summarised)

- **Implementation:** carry out one phase of a written plan on its own branch, commit per task, and have another agent
  review the diff before merging.
- **Labelling:** two agents label the same resumes from the page images, each told not to look at the other's labels or
  at the source text; a third checks the result against the pages.
- **Report:** take every number from `metrics.json` or compute it from the repository, and leave missing results as TODO.

The prompts the system sends to Gemini are in `ris/extract.py` and `ris/answer.py`.

## Where the AI was wrong

- **Test data in a prompt.** The degree example in the extraction prompt was a label value of a test resume, copied from
  the labelling guide. It was found after tuning and replaced before the final evaluation. A second test value stayed in
  the guide, though never in the prompt, until a later AI fact-check found it (`docs/tuning.md`).
- **Labels that agreed but were wrong.** Both labelling agents put the printed technology line into project descriptions,
  so their 100% agreement hid the problem. The third agent noticed it when checking the pages, added a rule and corrected
  18 descriptions.
