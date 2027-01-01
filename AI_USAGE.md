# AI usage

## What I did

- **Direction:** I proposed the system's architecture and set the requirements and constraints, including a hybrid RAG.
  I asked for the second round and required it to change the method instead of the prompt.
- **Requirements:** I asked the recruiter about the points the assignment left open: the API key used for grading, the
  format of the question file, the input of `index`, and resumes in Vietnamese.
- **Data:** I collected 20 real resumes as a layout reference for p30 to p35 (not in the repository;
  `data/ATTRIBUTION.md`), and wrote the final `job_description.md`, replacing an AI draft.
- **Labels of 10 main-set resumes:** AI drafted them first; I reviewed the draft, then typed every label by hand. My
  version is the one used for scoring. It came out identical to the draft.
- **Labels of p36 to p41:** I made my own set by hand (`labels/manual/ie_gold_hand.json`) to check the AI's set. The
  scores use the AI's set, which existed before the holdout was run.
- **Review:** I reviewed the AI-made labels of p26 to p41, all 72 questions and the redone job-description answers
  (`labels/PROVENANCE.md`).

## What AI did

| Tool | Used for |
|---|---|
| Claude Code (Anthropic Claude agents) | The plans, code, tests, synthetic resumes, labels, questions, tuning, the search for papers, error analysis and documents, including this file. Other Claude agents reviewed the work. |
| Gemini API (`gemini-3.5-flash-lite`, `gemini-embedding-2`) | Part of the system itself: extraction, transcription of scans, answers and embeddings. |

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

- Test data got into a prompt. The degree example in the extraction prompt was a label value of a test resume, copied from
  the labelling guide. It was found after tuning and replaced before the final evaluation. A second test value stayed in
  the guide, though never in the prompt, until a later AI fact-check found it (`docs/tuning.md`).
- Two labellers agreed and were both wrong. Both labelling agents put the printed technology line into project descriptions,
  so their 100% agreement hid the problem. The third agent noticed it when checking the pages, added a rule and corrected
  18 descriptions.
- A document made a false claim. `docs/experiments.md` said the baseline analysis was written before any other
  configuration was run. A reviewing agent compared it with the git history: the shipped system had been scored 8 minutes
  earlier. The sentence was corrected.
- The AI diagnosed a problem wrongly. After the holdout run, the AI said that citations were missing because the model gave no quotes, and
  wrote a fix for that. Rescoring changed nothing. On one dev question the model had copied "·" as the letter "p", so its quotes were not on the page. The
  fix and the log were corrected.
