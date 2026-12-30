# Label provenance

All labels except those of p26-p29, p30-p35 and p36-p41 (see the last three sections) were drafted and checked by AI (Claude) agents, then reviewed by the author on 2026-12-30 (the author's own statement). The review led to no change in the committed label files.

## ie_gold.json

- `human_reviewed: true`
- **Authored by:** two Claude agents, A and B, each instructed to label all 14 resumes from the rendered page images without seeing the other's labels or `data/personas/`. Their unedited output is in `passes/A.json` and `passes/B.json`.
- **Checked by:** a third Claude agent, C, which wrote the final file. C could see A, B and the personas.
- **Agreement between A and B:** 530 of 530 units (100%), computed on the unedited files. **Disagreements adjudicated:** 0.
  - One unit is: each of `name`, `email`, `phone` per resume; each skill in the union of both skill sets; each field of each list item. Items are paired by name similarity (education: degree and school; experience: title and company; projects and certifications: name). An unpaired item would count every field as a disagreement.
  - Units agree only when the strings are exactly equal, or both are `null`.
  - The separation rests on the instructions given to the agents, not on a sandbox. A and B are the same kind of model with the same guide, so they can share mistakes. This number shows consistency; it does not measure accuracy.
- **What C checked:**
  - All pages of all 14 resumes against the labels, p10 and p19 at higher resolution for Vietnamese diacritics.
  - Text fields of p01, p03, p05, p11 and p24 also by code against the PDF text layer. The other nine have no text layer.
  - The labels against `data/personas/`: 34 of 530 units differed, and each was looked up on the page.
- **What C changed:** 18 project descriptions. A and B had both put the printed technology line at the start; the guide did not cover this, so a rule was added and the line removed.
- **Kept although the persona differs (the page wins):** 15 `degree` values (printed separator, for example "BSc · Statistics") and one curly apostrophe in p24.
- **Split:** dev = p01 p03 p05 p06 p08 p14 p16 p19; test = p07 p10 p11 p15 p18 p24.

## qa_gold.jsonl

- `human_reviewed: true`
- **Authored by:** a Claude agent, from the personas and rendered pages. It did not open the extraction label files.
- **Checked by:** a second Claude agent.
- **What was checked:** all 8 list sets and the 4 jd questions decided again across the 25 resumes before the gold was opened (all matched); facts and source pages of the single and compare questions; no answer found for any of the 8 unanswerable questions. Scan and photo pages were read as images, the 13 text PDFs through their text layer.
- **Changed by the second check:** q02 lost one reject string, q08 wording loosened, wrong-winner rejects added to q18-q20, q23 reworded, duplicate accept strings removed from q04 and q19.
- **Known limits:** scoring is by string rules, so q17 still passes if the two jobs are swapped and the q18-q20 rejects cover only common phrasings.

## qa_tune.jsonl and qa_holdout.jsonl (added 2026-12-30)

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
