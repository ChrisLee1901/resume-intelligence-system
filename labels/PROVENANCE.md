# Label provenance

Labels and questions were made by AI (Claude) agents unless a section below says otherwise. The author's own part in the extraction labels is described under `ie_gold.json` and `holdout/ie_gold.json`.

## ie_gold.json

- `human_reviewed: true`
- **Resumes:** 10 (dev = p01 p03 p05 p06 p08; test = p07 p10 p11 p15 p18). The earlier file had 14; p14, p16, p19 and p24, which only AI had labelled, were removed on 2026-12-31.
- **First draft:** two Claude agents, A and B, labelled the 14 resumes from the page images without seeing each other's labels or `data/personas/` (`passes/A.json`, `passes/B.json`; they agreed on 530 of 530 units, which shows consistency, not accuracy). A third agent, C, checked them against the pages and removed the printed technology line from 18 project descriptions.
- **Author:** states that on 2026-12-31 they read each of the 10 resumes and typed the labels by hand.
- **Not independent:** the typed file is identical to the AI draft in all 374 compared values. The draft was in the repository before the typing, so these labels do not count as a second, independent labelling.

## qa_gold.jsonl

- `human_reviewed: false` (q21-q24 were redone by AI after the author's review; see `job_description.md` below)
- **Authored by:** a Claude agent, from the personas and rendered pages. It did not open the extraction label files.
- **Checked by:** a second Claude agent.
- **What was checked:** all 8 list sets and the 4 jd questions decided again across the 25 resumes before the gold was opened (all matched); facts and source pages of the single and compare questions; no answer found for any of the 8 unanswerable questions. Scan and photo pages were read as images, the 13 text PDFs through their text layer.
- **Changed by the second check:** q02 lost one reject string, q08 wording loosened, wrong-winner rejects added to q18-q20, q23 reworded, duplicate accept strings removed from q04 and q19.
- **Known limits:** scoring is by string rules, so q17 still passes if the two jobs are swapped and the q18-q20 rejects cover only common phrasings.

## job_description.md

- The author states that they wrote the current file on 2026-12-31. It replaces an AI draft.
- The answers to the jd questions (q21-q24, t11-t13, h11-h13) were redone for this file on 2026-12-31 by one Claude agent from the resumes, before the system was run on it and without reading any system output. q23, t13 and some wording changed with them. No person has reviewed them. h11-h13 are holdout questions changed after the first holdout run, so scores on these 10 are not comparable with earlier ones.

## qa_tune.jsonl+qa_holdout.jsonl (added 2026-12-30)

- `human_reviewed: false`
- 40 questions over the same 25 resumes as `qa_gold.jsonl`: 20 for tuning the second round (t01-t20), 20 held out (h01-h20). Each file has 7 list, 3 compare, 3 jd, 3 single and 4 unanswerable questions, 6 of them in Vietnamese.
- **Authored by:** one Claude agent, from the personas and the rendered pages, before the second round's changes were tried on them.
- **Checked by:** the same agent only: a script decided all 25 resumes for every list and every jd question that asks for candidates, and the agent compared the results with the pages. No second agent and no person checked them.
- The same agent wrote both files, and the 25 resumes are the ones the system was tuned on, so the holdout questions are new but the resumes are not.

## Resume files

The scans and photos are simulated by `data/degrade.py`; none was made with a camera or scanner.

## p26-p29 (added 2026-12-30)

- `human_reviewed: true`: reviewed by the author on 2026-12-30 (the author's own statement).
- Four synthetic intern resumes (text PDF, one page each), in `data/resumes_extra/`; labels in `extra/ie_gold.json`. Content and labels were written by one Claude agent in one session.
- No independent A/B passes, so they are not part of the agreement figure above and not in `passes/`. The figures above describe the original 14 resumes only.
- Checked by the same agent: label strings (dates excluded) found in the PDF text layer; pages viewed as images. A second Claude agent then compared all labels, dates included, with the rendered pages and found no mismatch.
- The agent that wrote the labels also wrote the pages, so they were not labelled blind from the rendered page.
- Not part of the 25-resume corpus: retrieval and the questions in `qa_gold.jsonl` never see them, and the QA gold was not checked against them. Only extraction is scored on them, as one group apart from the 14 resumes above; their `split` field is not used.

## p30-p35 (added 2026-12-30)

- `human_reviewed: true`: reviewed by the author on 2026-12-30 (the author's own statement), after labelling by one Claude Opus agent; no changes were reported. The first scores were recorded before this review was reported.
- Six resume images, one page each, in `data/resumes_extra/`; labels in `extra/ie_gold.json`.
- **Labelled by:** one Claude agent, from the rendered images only, blind to the source text of the pages and to any system output. The separation rests on the instructions given to the agent, not on a sandbox.
- **Checked by:** the same agent, in one second pass comparing every value with enlarged crops of the images. It changed no label.
- No independent A/B passes, so there is no agreement figure and they are not in `passes/`.
- The rules under "Added for p30-p35" in `LABEL_GUIDE.md` were written before the images were opened, but the task brief had named the kinds of case to cover. After the images were seen, still before any system output, three points were added: a role on the title line, a field printed next to "exchange semester", and prizes under a shared heading.
- As with p26-p29, only extraction is scored on them, and their `split` field is not used. After the first scores, every mismatch was checked on the images by another Claude agent (the one that wrote the pages); no label was wrong and none was changed.

## holdout/ie_gold.json

- `human_reviewed: false`
- Six resumes, p36-p41, in `data/resumes_holdout/` (p40 has two pages, the others one).
- **Labelled by:** one Claude agent, from the rendered pages only (for p41 also the PDF text layer), blind to the source text of the pages and to any system output. The separation rests on the instructions given to the agent, not on a sandbox.
- **Checked by:** the same agent, in a second full pass against enlarged crops of the images. No independent A/B passes, so there is no agreement figure.
- The rules under "Added for p36-p41" in `LABEL_GUIDE.md` were written after the images were seen. The task brief had named two of the cases (vague dates, two phone numbers).
- **Separate hand labels by the author:** `manual/ie_gold_hand.json` (2026-12-31) labels p36-p41 again, by the author's own statement by hand. It is not scored and did not change this file. 229 of 338 values are the same string as here. An AI assistant read the other 109 and judged them differences of format, except two slips in the hand labels.
