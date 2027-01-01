# Label provenance

## What I did myself

- **Extraction labels, main set:** I read each of the 10 resumes and typed all the labels by hand (`ie_gold.json`).
- **Extraction labels, p36-p41:** I labelled these six resumes by hand (`manual/ie_gold_hand.json`), as a check on the scored file.
- **Real resumes:** I collected 20 real resumes, with their owners' consent, as a layout reference for p30-p35
  (`data/ATTRIBUTION.md`). They are not labelled, scored or in the repository.
- **Job description:** I wrote `job_description.md`.
- **Review:** I reviewed the labels of p26-p41, the 32 main questions, the 40 later questions and the redone job-description answers.

AI (Claude agents) drafted the rest, as listed below. `human_reviewed` says whether I reviewed the current file.

## ie_gold.json

- `human_reviewed: true`
- 10 resumes: dev p01 p03 p05 p06 p08, test p07 p10 p11 p15 p18. Typed by me on 2026-12-31.
- AI drafts (`passes/A.json`, `passes/B.json`, then a check by a third agent) existed before I typed them. My typed labels
  came out identical to the AI draft.
- The file had 14 resumes until 2026-12-31; p14, p16, p19 and p24, labelled only by AI, were removed. Documents about
  version 1.1 still refer to 14.

## qa_gold.jsonl

- `human_reviewed: true`
- 32 questions written by one AI agent and checked by a second; I reviewed them. AI then redid the answers to q21-q24 for my new job
  description (also t11-t13 and h11-h13 below), before the system was run on it. I reviewed those 10 answers too.

## qa_tune.jsonl+qa_holdout.jsonl

- `human_reviewed: true`
- 20 tuning and 20 holdout questions, written and checked by one AI agent, over the same 25 resumes.

## p26-p29

- `human_reviewed: true`
- Written and labelled by one AI agent, compared with the pages by a second, reviewed by me on 2026-12-30.

## p30-p35

- `human_reviewed: true`
- Labelled by one AI agent from the images only, reviewed by me on 2026-12-30 without changes, after the first scores were recorded.

## holdout/ie_gold.json

- `human_reviewed: true`
- p36-p41, labelled and checked by one AI agent from the rendered pages. This is the scored file.
- My hand labels give the same string for 229 of 338 values. An AI assistant read the other 109 and judged them differences of
  format, except two slips in my labels.

The scans and photos among the resumes are simulated by `data/degrade.py`.
