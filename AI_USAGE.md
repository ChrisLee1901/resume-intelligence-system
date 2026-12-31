# AI usage

## What AI did

| Tool | Used for |
|---|---|
| Claude Code (Anthropic Claude agents) | The plans, code, tests, synthetic resumes, labels, questions, tuning, the search for papers, error analysis and documents, including this file. Other Claude agents reviewed the work. |
| Gemini API (`gemini-3.5-flash-lite`, `gemini-embedding-2`) | Part of the system itself: extraction, transcription of scans, answers and embeddings. |

## What the author did

- Proposed the system's architecture, by the author's own statement.
- Set the requirements and constraints, and asked for a second round that changes the method instead of the prompt.
- Collected 20 real resumes as a layout reference for p30 to p35 (not in the repository; `data/ATTRIBUTION.md`).
- Reviewed the labels that AI had drafted, then typed the extraction labels of 10 main-set resumes by hand (identical
  to the AI draft in all 374 values, so not an independent labelling) and labelled p36 to p41 by hand in
  `labels/manual/ie_gold_hand.json` (not scored). By the author's own statement (`labels/PROVENANCE.md`).
- Wrote `job_description.md` on 2026-12-31, replacing an AI draft, by the author's own statement.

The scored holdout labels and the 40 later questions are AI-made and no person has reviewed the questions.

## Key prompts (summarised)

- **Implementation:** carry out one phase of a written plan on its own branch, commit per task, and have another agent
  review the diff before merging.
- **Labelling:** two agents label the same resumes from the page images, each told not to look at the other's labels or
  at the source text; a third checks the result against the pages. The later resumes p26 to p35 had one labelling agent each
  (`labels/PROVENANCE.md`).
- **Second round:** read the weaknesses of version 1.1 and papers on them, change the method, choose on dev and tuning data,
  freeze the code, run the holdout once, and log every run (`docs/improvement-log.md`).
- **Report:** take every number from `metrics.json` or compute it from the repository, and leave missing results as TODO. A second agent checks every number and claim.

The prompts the system sends to Gemini are in `ris/extract.py` and `ris/answer.py`.

## Where the AI was wrong

- **Test data in a prompt.** The degree example in the extraction prompt was a label value of a test resume, copied from
  the labelling guide. It was found after tuning and replaced before the final evaluation. A second test value stayed in
  the guide, though never in the prompt, until a later AI fact-check found it (`docs/tuning.md`).
- **Labels that agreed but were wrong.** Both labelling agents put the printed technology line into project descriptions,
  so their 100% agreement hid the problem. The third agent noticed it when checking the pages, added a rule and corrected
  18 descriptions.
- **A false claim in a document.** `docs/experiments.md` said the baseline analysis was written before any other
  configuration was run. A reviewing agent compared it with the git history: the shipped system had been scored 8 minutes
  earlier. The sentence was corrected.
- **A wrong diagnosis.** After the holdout run, the AI said that citations were missing because the model gave no quotes, and
  wrote a fix for that. Rescoring changed nothing. On one dev question the model had copied "·" as the letter "p", so its quotes were not on the page. The
  fix and the log were corrected.
