# Resume Intelligence System: report

Scores, token costs and latency come from `metrics.json`, which `python run.py eval --labels labels/ --output metrics.json`
rebuilds from recorded API responses without a key. Counts of resumes, layouts, labels and label changes come from
`data/`, `labels/` and `labels/PROVENANCE.md`. Other computed numbers are marked. Brackets are 95% bootstrap intervals.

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
| The model reads the file itself; no OCR engine | One path for text PDFs, scans, photos and multi-column pages. A PDF page with almost no text, or little text over a large image, counts as a scan, and the same call transcribes it for search and citation. |
| Code normalises dates, corrects page numbers and validates against `resume.schema.json` | These steps need no model. |
| BM25 fused with embeddings | Exact terms (product names, e-mail addresses) and paraphrases or Vietnamese text need different matching. If embedding fails, BM25 still works. |
| Passages chosen per resume, not a global top k | "Which candidates..." needs evidence from every resume; a global list can leave a person out. |
| A verdict per resume before the answer | The model has to look at each candidate before it names any. |
| Code builds the citations | A quote is kept only if it is found in that resume, and is replaced by the page's own words. On a scan it is compared with the model's transcription. |

We have not yet measured what each retrieval and answering choice contributes (section 5). With 25 short resumes, the
per-resume rule sends at least 150 of the 173 passages with every answerable question (computed from the index). The
ranker therefore decides little at this size; it matters more with longer resumes or a larger pool.

**Cost and latency.** All API calls were made on the Gemini free tier, so nothing was paid. At paid list prices, 25
resumes (25 calls) would cost USD 0.102, embeddings about USD 0.005 and 32 questions USD 0.218. Scaled to 30 resumes, extraction and indexing cost about USD 0.13. Median model
time was 3.6 s per resume (maximum 15.1 s) and 2.3 s per question (maximum 8.1 s), without failed attempts and waiting
for rate limits.

## 2. Data and labelling

**Resumes.** All 25 are synthetic: an AI model wrote the people and their text, and code rendered them. 21 are in
English and 4 in Vietnamese. There are 13 text PDFs, 6 image-only PDFs and 6 JPG/PNG images, with single-column,
two-column, sidebar, table, timeline and card layouts. Scans and photos are simulated in code with skew, blur, noise,
shadow and JPEG compression. Sources and licences are in `data/ATTRIBUTION.md`.

**Extraction labels** cover 14 resumes: 8 dev, 6 test. Extraction labels were drafted by one AI pass, repeated
independently by a second, and disagreements were resolved by a third; they were not reviewed by a human. The first two
passes agreed on all 530 units, so there was nothing to resolve. Their separation rests on the instructions given to the
agents, not on a sandbox, and both used the same kind of model and the same guide, so this shows consistency, not
accuracy. The third pass checked the labels against the pages and changed 18 project
descriptions, where both had included the printed technology line.

**Question labels** cover 32 questions, split evenly into dev and test: 8 on one candidate, 8 lists, 4 comparisons, 4
on the job description and 8 unanswerable. One AI agent wrote them and a second checked them; no human reviewed them.
Details are in `labels/PROVENANCE.md`.

**Use of the splits.** Prompts and settings were tuned on dev only (`docs/tuning.md`). One leak was found: an example
in the extraction prompt was a label value from a test resume. It was replaced before the final evaluation.

## 3. How the metrics are computed

No LLM is used as a judge; every score is a rule in `ris/metrics.py`. Full definitions are in `metrics.json`.

- **Extraction precision, recall, F1.** Each field value counts once; list entries are paired by their number of equal
  fields. *Strict* needs equal text after normalising case, spaces, dashes and quotes; bullets count as spaces, and
  in degrees the separators " · ", " in ", "," and " - " count as equal (one test value, in p10, is correct only because
  of this). *Relaxed* also accepts text with
  character similarity of at least 0.8, but dates, e-mail and phone stay strict. *Micro* pools all values; *macro*
  averages the 18 fields.
- **Recall@K, MRR@10.** The unit is a (resume, page) pair. Recall@K is the share of a question's source pages among the
  first K distinct pairs; MRR uses the rank of the first source page. List questions are reported separately.
- **Answer accuracy** (non-list questions). The answer must contain a string from every accepted group and no rejected
  string. A refusal is wrong.
- **List precision, recall, F1.** Predicted people are those cited or named in full, compared with the expected set.
- **Citation precision** is the share of cited pages that are labelled sources. **Citation recall** is the share of
  source resumes with at least one correct page cited.
- **Correct refusal** is the share of unanswerable questions declined; **false refusal** is the same for answerable ones.
- **Intervals** are 95% percentile bootstraps (1,000 resamples) over resumes or questions. [1.00, 1.00] only means that
  no error occurred in that sample.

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

**Retrieval** (ranking only, before passages are selected)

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

**Weakest point of the baseline.** The baseline ranks with BM25, sends the 10 best passages overall and lets the model
write the answer before the verdicts. Every configuration also sends all passages of a candidate named in the question. Its Recall@5 is 0.45 for list questions and 0.83 for the others (computed from the
committed code and labels, not yet in `metrics.json`). Ten passages cannot cover a list whose evidence spans 16 pages.

> **TODO: results pending.** The live run stopped when the daily API quota ran out. No experiment has been scored, so no
> cell is estimated. Fill the table from `metrics.json` once the run is complete.

| Configuration | One change from baseline | List F1 | Answer acc. | Correct refusal | Citation P / R | USD | s / question |
|---|---|---|---|---|---|---|---|
| Baseline | none | TODO | TODO | TODO | TODO | TODO | TODO |
| Hybrid | adds embeddings to the ranking | TODO | TODO | TODO | TODO | TODO | TODO |
| Per resume | opening passage + 2 best others of every resume | TODO | TODO | TODO | TODO | TODO | TODO |
| Verdict first | verdicts before the answer | TODO | TODO | TODO | TODO | TODO | TODO |
| *Shipped* | *all three, with up to 7 best others* | TODO | TODO | TODO | TODO | TODO | TODO |
| *All passages* | *shipped, without selection* | TODO | TODO | TODO | TODO | TODO | TODO |
| *Shipped, repeated* | *none; shows run-to-run noise* | TODO | TODO | TODO | TODO | TODO | TODO |

**TODO: why each change helped or did not.** Rows in italics are references, not single changes.

## 6. Error analysis

Selected errors; `docs/errors.md` has more detail. Test errors were read after the system was frozen and led to no change. The fixes are proposals and were not tested.

| # | Where | What happened | Cause | Possible fix |
|---|---|---|---|---|
| 1 | q12, list, test | "Who gives no phone number?" returned 8 people instead of 4. | The four numbers were in the prompt, but the model still marked those people as matching. Its quotes were e-mail addresses, which exist but prove nothing about a phone. | Answer from the extracted `phone` field, which is empty for exactly the right four. |
| 2 | q23, job, dev | "Who meets every must-have except AWS?" named Adrian Velmore and missed Nguyễn Minh Khôi. | The needed evidence was in the prompt; the model rejected the resume without giving a reason. | One verdict per requirement, combined in code. |
| 3 | q31, unanswerable, dev | The text says the resume does not state the fact, but `answerable` is true. | The model contradicts itself and the code trusts the flag. | A second check when the text says the fact is not stated. |
| 4 | p19 simulated scan, dev | Job end date 2012-12 instead of 2014-12. | A copying error: the model's transcription and quote have the right date. This is the only error left under relaxed matching. | Compare dates with the entry's own quote. |
| 5 | p19 simulated scan, dev | School "Duyên Hải" read as "Duy Hải", in two fields. | Misread image. The quote check cannot see it, because it compares with the same transcription. | Read scans twice and flag differences. |
| 6 | p07 simulated photo, test | Technology line kept in two project descriptions. | The model did not follow the prompt rule. | A separate field for technologies. |
| 7 | p09 simulated scan, unlabelled | Nine skills returned as three, one per table row. No score shows it. | Table rows were taken as items. | Split at commas in code; label this layout. |
| 8 | q24, job, test | Correct answer (PostgreSQL is missing), but the citations do not support it. Citation precision is still 1.00. | The model altered the one useful quote, so code dropped it. | Retry the match without the added title. |

**Pattern.** Errors 1, 2, 3 and 8 are about something a resume does *not* say. A quote can prove that a fact is present,
not that it is missing. Retrieval caused none of the three failed questions (1 to 3): for 1 and 2 the evidence was in the prompt, and 3 has no answer.

## 7. Limitations

- **Labels.** AI made and checked all labels; no human reviewed them. A mistake shared by the AI passes would go
  unnoticed.
- **String scoring.** Without an LLM judge or human grading, a correct answer in unexpected words can fail, and a wrong
  one that contains the expected strings can pass.
- **Synthetic, easy data.** 19 of 25 resumes come from one Typst source file with 13 designs; the other 6 use RenderCV
  themes. Real resumes are messier, so expect lower scores on them.
- **No real photographs or scans.** The degradation is simulated, so results on camera images are unknown.
- **Small test split.** It has 6 resumes and 16 questions, of which 4 are lists and 4 unanswerable. One error moves a
  score by several points, and the intervals are wide.
- **List Recall@5 has a ceiling.** Some lists have more than 5 source pages (up to 16), so even a perfect ranking
  reaches only 0.88 on average (computed from the labels).
- **Recall measures the ranker only,** not the passages sent to the model.
- **Extra names are not penalised** in answers to job-description questions, so naming too many people can still pass.
- **Citation precision is page-level.** It does not check that the quote supports the answer (error 8).
- **One model run.** Output varies: during tuning, q31 failed in some runs and passed in others. The intervals cover
  the choice of questions and resumes, not this variation.
- **Scale.** The per-resume rule was tried on 25 resumes only. Prompt size and cost per question grow with the pool.
