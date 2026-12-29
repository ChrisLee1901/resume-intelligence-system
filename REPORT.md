# Resume Intelligence System: report

Scores, token costs and latency come from `metrics.json`, which `python run.py eval --labels labels/ --output
metrics.json` rebuilds from recorded API responses without a key. Counts of resumes and labels come from `data/` and
`labels/`; other computed numbers are marked. Brackets are 95% bootstrap intervals.

## 1. Architecture and choices

```
file -> page text (PyMuPDF) -> one Gemini call -> JSON + transcription of scanned pages
     -> passages (section titles, max 250 words) -> BM25 + embeddings, rank fusion
     -> opening passage + best others, up to 8 per resume -> one Gemini call: verdict per resume, then answer
     -> code checks quotes, cites
```

Extraction and answers use `gemini-3.5-flash-lite`; embeddings use `gemini-embedding-2`.

| Choice | Why |
|---|---|
| The model reads the file itself; no OCR engine | One path for text PDFs, scans, photos and multi-column pages. The same call transcribes scanned pages for search and citation. |
| BM25 fused with embeddings | Exact terms and paraphrases need different matching. If embedding fails, BM25 still works. |
| Passages chosen per resume, not a global top k | A global list can leave a person out of "Which candidates...". |
| A verdict per resume before the answer | The model looks at each candidate before it names any. |
| Code builds the citations | A quote is kept only if it is found in that resume, and is replaced by the page's own words. On a scan it is compared with the model's transcription. |

Section 5 tests the ranking, selection and verdict choices one at a time. With 25 short resumes, the per-resume rule
sends 150 to 156 of the 173 passages with every answerable question, so the ranker decides little at this size.

**Cost and latency.** Costs are token counts times the paid list prices, not a bill. 25 resumes (25 calls) cost USD
0.102, embeddings about USD 0.005 and 32 questions USD 0.218. Scaled to 30 resumes, extraction and indexing cost about
USD 0.13. Median model time was 3.6 s per resume (maximum 15.1 s) and 2.3 s per question (maximum 8.1 s), without
failed attempts and waiting for rate limits.

## 2. Data and labelling

**Resumes.** All 25 of the main set are synthetic: an AI model wrote the people and their text, and code rendered them. 21 are in
English and 4 in Vietnamese. There are 13 text PDFs, 6 image-only PDFs and 6 JPG/PNG images, in single-column,
multi-column and designed layouts. Scans and photos are simulated in code (skew, blur, noise, shadow, compression).
Sources and licences are in `data/ATTRIBUTION.md`.

**Extraction labels** cover 14 resumes: 8 dev, 6 test. Extraction labels were drafted by one AI pass, repeated
independently by a second, and disagreements were resolved by a third; the author then reviewed them. The first
two passes agreed on all 530 units, so there was nothing to resolve. Both used the same kind of model and guide, and
were kept apart by instructions only, so this shows consistency, not accuracy. The third pass checked the labels
against the pages and changed 18 project descriptions, where both had included the printed technology line.

**Extra set.** Four more resumes (p26 to p29) are scored for extraction only, apart from the 14 above. They are simple
one-page text PDFs; one AI agent wrote both the people and the labels, so they were not labelled blind, and the author
then reviewed them. No question or retrieval score includes them.

**Question labels** cover 32 questions, split evenly into dev and test: 8 on one candidate, 8 lists, 4 comparisons, 4
on the job description and 8 unanswerable. One AI agent wrote them and a second checked them; the author then reviewed them
(`labels/PROVENANCE.md`).

**Use of the splits.** Prompts and settings were tuned on dev only (`docs/tuning.md`). One leak into the prompt was found: an example
in the extraction prompt was a label value from a test resume. It was replaced before the final evaluation. A second test value was in the label guide only, never in the prompt.

## 3. How the metrics are computed

No LLM is used as a judge, so there was no judge to validate by hand and no such hand check was done. Every score is a
rule in `ris/metrics.py`. Full definitions are in `metrics.json`.

- **Extraction precision, recall, F1.** Each field value counts once; list entries are paired by their number of equal
  fields. *Strict* needs equal text after normalising case, spaces, dashes, quotes and bullets; separators in degrees
  count as equal (one test value, in p10, is correct only because of this). *Relaxed* also accepts text with character
  similarity of at least 0.8, but dates, e-mail and phone stay strict. *Micro* pools all values; *macro* averages the
  18 fields.
- **Recall@K, MRR@10.** The unit is a (resume, page) pair. Recall@K is the share of a question's source pages among
  the first K distinct pairs; MRR uses the rank of the first source page. List questions are reported separately.
- **Answer accuracy** (non-list questions). The answer must contain a string from every accepted group and no rejected
  string. A refusal is wrong.
- **List precision, recall, F1.** Predicted people are those cited or named in full, compared with the expected set.
- **Citation precision** is the share of cited pages that are labelled sources, whatever the quote says (error 7).
- **Citation recall** is the share of source resumes with at least one correct page
  cited.
- **Correct refusal** is the share of unanswerable questions declined; **false refusal** is the same for answerable
  ones.
- **Intervals** are 95% percentile bootstraps (1,000 resamples) over resumes or questions. [1.00, 1.00] only means no
  error in that sample.

## 4. Results

**Extraction, F1** (precision and recall equal F1 in every row)

| | Resumes / values | Strict micro | Strict macro | Relaxed micro |
|---|---|---|---|---|
| All | 14 / 527 | 0.987 [0.967, 1.000] | 0.984 [0.961, 1.000] | 0.998 [0.994, 1.000] |
| Dev | 8 / 316 | 0.984 [0.954, 1.000] | 0.983 [0.949, 1.000] | 0.997 [0.989, 1.000] |
| **Test** | 6 / 211 | 0.991 [0.970, 1.000] | 0.989 [0.963, 1.000] | 1.000 [1.000, 1.000] |
| Text PDF | 5 / 226 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| Scanned PDF | 4 / 154 | 0.968 [0.915, 1.000] | 0.967 [0.898, 1.000] | 0.994 [0.980, 1.000] |
| Image | 5 / 147 | 0.986 [0.964, 1.000] | 0.984 [0.952, 1.000] | 1.000 [1.000, 1.000] |

Seven of 527 values are wrong under strict matching. The fields below 1.000 are project description (0.900),
experience description (0.943), school (0.944), certification issuer (0.957) and job end date (0.971).

On the extra set (4 resumes, 112 values): strict micro F1 0.991 [0.975, 1.000], strict macro 0.986 [0.944, 1.000],
relaxed micro 1.000 [1.000, 1.000]. One value is wrong: a project description that keeps its tools line. These pages are easy, so
this adds little evidence.

**Retrieval** (ranking only, before passages are selected; some lists have more than 5 source pages, so list Recall@5
cannot exceed 0.88)

| | Questions | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|---|---|
| Non-list, all | 16 | 0.61 [0.41, 0.83] | 0.84 [0.66, 1.00] | 0.86 [0.71, 1.00] | 0.98 [0.94, 1.00] | 0.84 [0.69, 0.97] |
| Non-list, test | 8 | 0.79 [0.58, 0.94] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| List, all | 8 | 0.23 [0.13, 0.34] | 0.49 [0.33, 0.67] | 0.63 [0.45, 0.82] | 0.79 [0.59, 0.96] | 0.94 [0.81, 1.00] |
| List, test | 4 | 0.18 [0.04, 0.29] | 0.52 [0.29, 0.85] | 0.64 [0.34, 0.90] | 0.78 [0.44, 1.00] | 0.88 [0.63, 1.00] |

**Question answering** (n = questions)

| | All | Dev | **Test** |
|---|---|---|---|
| Answer accuracy | 0.94 [0.81, 1.00], n=16 | 0.88 [0.63, 1.00], n=8 | 1.00 [1.00, 1.00], n=8 |
| List precision | 0.94 [0.81, 1.00], n=8 | 1.00 [1.00, 1.00], n=4 | 0.88 [0.63, 1.00], n=4 |
| List recall | 1.00 [1.00, 1.00], n=8 | 1.00 [1.00, 1.00], n=4 | 1.00 [1.00, 1.00], n=4 |
| List F1 | 0.96 [0.88, 1.00], n=8 | 1.00 [1.00, 1.00], n=4 | 0.92 [0.75, 1.00], n=4 |
| Citation precision | 0.98 [0.94, 1.00], n=24 | 1.00 [1.00, 1.00], n=12 | 0.96 [0.88, 1.00], n=12 |
| Citation recall | 0.98 [0.94, 1.00], n=24 | 0.96 [0.88, 1.00], n=12 | 1.00 [1.00, 1.00], n=12 |
| Correct refusal | 0.88 [0.63, 1.00], n=8 | 0.75 [0.25, 1.00], n=4 | 1.00 [1.00, 1.00], n=4 |
| False refusal | 0.00 [0.00, 0.00], n=24 | 0.00 [0.00, 0.00], n=12 | 0.00 [0.00, 0.00], n=12 |

## 5. Task 2: improvement experiments

**Weakest point of the baseline: retrieval for list questions.** The baseline ranks with BM25, sends the 10 best
passages overall and lets the model write the answer before the verdicts. Its Recall@5 is 0.45 on list questions and
0.83 on the others; the passages it sends hold 0.57 of the source pages of list questions and 0.96 of the others. Ten
passages cannot cover a list whose evidence spans up to 16 pages.

The next three rows each change one thing in the baseline; rows in italics are references. Scores cover
all 32 questions (dev and test). *Refusal* is correct/false refusal, *Citation* is precision/recall, *USD* is the cost
of answering all 32 questions and *s* the mean seconds per question.

| Configuration | Change | List F1 | Answer acc. | Refusal | Citation | USD | s |
|---|---|---|---|---|---|---|---|
| Baseline | none | 0.65 | 0.81 | 1.00/0.00 | 0.83/0.75 | 0.049 | 2.7 |
| Hybrid | embeddings added to ranking | 0.84 | 0.81 | 0.88/0.00 | 0.89/0.88 | 0.045 | 3.3 |
| Per resume | opening + 2 best of every resume | 0.77 | 0.81 | 0.75/0.04 | 0.85/0.85 | 0.150 | 4.3 |
| Verdict first | verdicts before the answer | 0.58 | 0.94 | 0.88/0.04 | 0.92/0.81 | 0.049 | 3.1 |
| *Shipped* | *all three, up to 8 per resume* | 0.96 | 0.94 | 0.88/0.00 | 0.98/0.98 | 0.218 | 2.5 |
| *All passages* | *shipped, without selection* | 0.96 | 0.94 | 1.00/0.00 | 1.00/0.95 | 0.224 | 4.6 |
| *Shipped, repeated* | *none (run-to-run noise)* | 1.00 | 0.94 | 0.88/0.00 | 1.00/0.98 | 0.221 | 4.4 |

One question moves list F1 or refusal by up to 0.13 and accuracy by 0.06, so a difference of one question is not
evidence. Latency is noisy: the same shipped requests took 2.5 s and 4.4 s on average in two runs, so it does not rank
the rows.

- **Hybrid helped lists.** Four became complete because passages that BM25 left out reached the prompt. The limit of
  10 stays: a list of 12 people did not improve. It lost one person on q13 and one correct refusal (q25).
- **Per resume found more people but added wrong ones.** The 12-person list became complete, but three others gained
  one wrong person each. Two refusals were lost, for example a TOEIC score made up from an IELTS line. It costs three
  times the baseline.
- **Verdict first fixed two comparisons** (q18, q19). Answering first, the model quoted the right figures and drew the
  wrong conclusion; all three answer-first rows fail both, all four verdict-first rows pass both. It cannot add
  missing passages, so list F1 fell from 0.65 to 0.58 (one question, q16, wrongly refused), and it lost one correct refusal.
- **Shipped has the best lists of the retrieval configurations, at 4.5 times the baseline's cost.** All source pages
  are in the prompt, mostly because nearly everything is sent. All passages has the same list F1 and accuracy and one
  more correct refusal for 3% more, so there is **no evidence that selection helps at 25 resumes**.

We kept shipped. On dev, verdict first ties with it on the sum of question outcomes (14.0 of 16, computed), and we
preferred complete lists. All passages scored 15.0, one question more; it stays a reference only, because the task asks for retrieval and its prompt grows with every resume. That criterion was chosen after seeing the results, and the prompt had been tuned with
shipped's settings, which favours it. Per-question changes are in `docs/experiments.md`.

## 6. Error analysis

Selected errors; more in `docs/errors.md`. Test errors were read after the system was frozen and led to no change. The
fixes are untested proposals.

| # | Where | What happened | Cause | Possible fix |
|---|---|---|---|---|
| 1 | q12, list, test | "Who gives no phone number?" returned 8 people instead of 4. | The four numbers were in the prompt, but the model still marked those people, quoting irrelevant e-mail addresses. | Answer from the extracted `phone` field, which is empty for exactly the right four. |
| 2 | q23, job, dev | "Who meets every must-have except AWS?" named Adrian Velmore and missed Nguyễn Minh Khôi. | The needed evidence was in the prompt; the model rejected the resume without giving a reason. | One verdict per requirement, combined in code. |
| 3 | q31, unanswerable, dev | The text says the resume does not state the fact, but `answerable` is true. | The model contradicts itself and the code trusts the flag. | A second check when the text says the fact is not stated. |
| 4 | p19 simulated scan, dev | Job end date 2012-12 instead of 2014-12. | A copying error: the quote has the right date. The only error left under relaxed matching. | Compare dates with the entry's own quote. |
| 5 | p19 simulated scan, dev | School "Duyên Hải" read as "Duy Hải", in two fields. | Misread image. The quote check compares with the same transcription. | Read scans twice and flag differences. |
| 6 | p09 simulated scan, unlabelled | Nine skills returned as three, one per table row. No score shows it. | Table rows were taken as items. | Split at commas in code; label this layout. |
| 7 | q24, job, test | Correct answer (no PostgreSQL), but the citations do not support it. Citation precision is still 1.00. | The model altered the one useful quote, so code dropped it. | Retry the match without the added title. |

**Pattern.** Errors 1, 2, 3 and 7 are about something a resume does *not* say. A quote can prove that a fact is
present, not that it is missing. Retrieval caused none of the three failed questions (1 to 3).

## 7. Limitations

- **Labels.** AI drafted all labels and questions; one person, the author, reviewed them afterwards and changed none. A mistake shared with the drafts can still go unnoticed.
- **String scoring.** A correct answer in unexpected words can fail, and a wrong one that contains the expected
  strings can pass.
- **Synthetic, easy data.** 19 of 25 resumes come from one Typst source file with 13 designs; the other 6 use RenderCV
  themes. Scans and photos are simulated. Real resumes and camera images are messier, so expect lower scores on them.
- **Small test split.** It has 6 resumes and 16 questions, of which 4 are lists and 4 unanswerable. One error moves a
  score by several points.
- **Extra names are not penalised** in answers to job-description questions.
- **Run-to-run variation.** Shipped was asked twice and q12 changed (F1 0.67, then 1.00); everything else ran once.
  The intervals cover the choice of questions and resumes, not this variation.
- **Scale.** Tried on 25 resumes only; prompt size and cost per question grow with the pool.
