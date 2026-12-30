# Resume Intelligence System: report

Scores, token costs and latency come from `metrics.json`, which `python run.py eval --labels labels/ --output
metrics.json` rebuilds from recorded API responses without a key. Brackets are 95% bootstrap intervals.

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

With 25 short resumes, the per-resume rule sends 150 to 156 of the 173 passages with every answerable question, so the ranker decides little at this size.

**Cost and latency.** Token counts times paid list prices: 25 resumes cost USD
0.102, embeddings about USD 0.005 and 32 questions USD 0.218. Scaled to 30 resumes, extraction and indexing cost about
USD 0.13. Median model time was 3.6 s per resume (maximum 15.1 s) and 2.3 s per question (maximum 8.1 s), without
failed attempts and waiting for rate limits.

## 2. Data and labelling

**Main set.** 25 synthetic resumes: an AI model wrote the people and their text, and code rendered them. 21 are in
English, 4 in Vietnamese; 13 are text PDFs, 6 image-only PDFs and 6 JPG/PNG images, with one or more columns. Scans and
photos are simulated in code (skew, blur, noise, shadow, compression). Sources: `data/ATTRIBUTION.md`.

**Extraction labels** cover 14 of them (8 dev, 6 test). Two independent AI passes agreed on all 530 units. Both used the
same kind of model and guide and were kept apart by instructions only, so this shows consistency, not accuracy. A third
AI pass checked the pages and removed the technology line from 18 project descriptions; the author then reviewed them.

**Extra set**, scored for extraction only and not part of QA. *p26 to p29* are simple one-page text PDFs, written and
labelled (not blind) by one AI agent and reviewed by the author. *p30 to p35* are six harder images: narrow sidebars, dense
text, a phone screenshot, a covered phone number. AI wrote them, another AI agent labelled them from the images alone and the author
reviewed the labels. Their layouts follow patterns in 20 real resumes the author collected, which are not
in the repository and were not sent to the Gemini API; an AI assistant (Claude) saw low-resolution thumbnails of them,
for layout only.

**Question labels** cover 32 questions, split evenly into dev and test: 8 on one candidate, 8 lists, 4 comparisons, 4
on the job description and 8 unanswerable. One AI agent wrote them, a second checked them and the author reviewed them.

**Use of the splits.** Prompts and settings were tuned on dev only (`docs/tuning.md`). One leak was found: an example in the
extraction prompt was a label value from a test resume. It was replaced before the final evaluation.

## 3. How the metrics are computed

No LLM is used as a judge, so no judge was validated by hand. Every score is a rule in
`ris/metrics.py`. Definitions are in `metrics.json`.

- **Extraction precision, recall, F1.** Each field value counts once; list entries are paired by their number of equal
  fields. *Strict* needs equal text after normalising case, spaces, dashes, quotes and bullets; separators in degrees
  count as equal (one test value, in p10, is correct only because of this). *Relaxed* also accepts text with character
  similarity of at least 0.8, but dates, e-mail and phone stay strict. *Micro* pools all values; *macro* averages the
  18 fields.
- **Recall@K, MRR@10.** Recall@K is the share of a question's source pages among the first K distinct (resume, page)
  pairs; MRR uses the rank of the first source page.
- **Answer accuracy** (non-list questions). The answer must contain a string from every accepted group and no rejected
  string. A refusal is wrong.
- **List precision, recall, F1.** Predicted people are those cited or named in full, compared with the expected set.
- **Citation precision** is the share of cited pages that are labelled sources, whatever the quote says (error 7);
  **citation recall** is the share of source resumes with at least one correct page cited.
- **Correct refusal** is the share of unanswerable questions declined; **false refusal**, of answerable ones.
- **Intervals** are 95% percentile bootstraps (1,000 resamples) over resumes or questions. [1.00, 1.00] only means no
  error in that sample.

## 4. Results

**Extraction, F1** (precision and recall equal F1, except in the last row: strict micro 0.900 and 0.916)

| | Resumes / values | Strict micro | Strict macro | Relaxed micro |
|---|---|---|---|---|
| All | 14 / 527 | 0.987 [0.967, 1.000] | 0.984 [0.961, 1.000] | 0.998 [0.994, 1.000] |
| Dev | 8 / 316 | 0.984 [0.954, 1.000] | 0.983 [0.949, 1.000] | 0.997 [0.989, 1.000] |
| **Test** | 6 / 211 | 0.991 [0.970, 1.000] | 0.989 [0.963, 1.000] | 1.000 [1.000, 1.000] |
| Text PDF | 5 / 226 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| Scanned PDF | 4 / 154 | 0.968 [0.915, 1.000] | 0.967 [0.898, 1.000] | 0.994 [0.980, 1.000] |
| Image | 5 / 147 | 0.986 [0.964, 1.000] | 0.984 [0.952, 1.000] | 1.000 [1.000, 1.000] |
| *Extra: text PDFs p26-p29* | 4 / 112 | 0.991 [0.975, 1.000] | 0.986 [0.944, 1.000] | 1.000 [1.000, 1.000] |
| *Extra: images p30-p35* | 6 / 227 | 0.908 [0.866, 0.966] | 0.919 [0.871, 0.963] | 0.961 [0.916, 0.991] |

In the main set 7 of 527 values are wrong under strict matching. The fields below 1.000 are project description (0.900),
experience description (0.943), school (0.944), certification issuer (0.957) and job end date (0.971).

The harder images score lowest. Their weakest field is project description (0.421 strict, 1.000 relaxed): 8 of 11 errors
there differ only in a role line or a full stop, a rule the prompt does not state. Section 6 has the other main errors.

**Retrieval** (ranking only, before passages are selected; some lists have more than 5 source pages, so list Recall@5
cannot exceed 0.88)

| | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 |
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

The next three rows each change one thing in the baseline; rows in italics are references. All 32 questions; *Refusal* is
correct/false refusal, *Citation* precision/recall, *USD* the cost of all questions, *s* the mean seconds per question.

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
evidence. Latency does not rank the rows: the same shipped requests took 2.5 s and 4.4 s in two runs.

- **Hybrid helped lists.** Four became complete because passages that BM25 left out reached the prompt. The limit of
  10 stays: a list of 12 people did not improve. It lost one person (q13) and one refusal (q25).
- **Per resume found more people but added wrong ones.** The 12-person list became complete, but three others gained
  one wrong person each. Two refusals were lost (one TOEIC score was made up). It costs three times the baseline.
- **Verdict first fixed two comparisons** (q18, q19). Answering first, the model quoted the right figures and drew the
  wrong conclusion; all three answer-first rows fail both, all four verdict-first rows pass both. It cannot add missing
  passages: list F1 fell to 0.58 (q16, wrongly refused), and it lost one correct refusal.
- **Shipped has the best lists of the retrieval configurations, at 4.5 times the baseline's cost.** Nearly everything
  is sent, so all source pages are in the prompt. All passages has the same list F1 and accuracy and one
  more correct refusal for 3% more, so there is **no evidence that selection helps at 25 resumes**.

We kept shipped. On dev, verdict first ties with it on the sum of question outcomes (14.0 of 16), and we preferred complete
lists. All passages scored 15.0, but it is a reference only: the task asks for retrieval and its prompt grows with every
resume. This criterion was chosen after seeing the results, and the prompt was tuned with shipped's settings, which
favours it. Details: `docs/experiments.md`.

## 6. Error analysis

More in `docs/errors.md`. Test errors were read after the system was frozen and changed nothing. Fixes are untested.

| # | Where | What happened | Cause | Possible fix |
|---|---|---|---|---|
| 1 | q12, list, test | "Who gives no phone number?" returned 8 people instead of 4. | The four numbers were in the prompt, but the model still marked those people, quoting irrelevant e-mail addresses. | Answer from the extracted `phone` field, which is empty for exactly the right four. |
| 2 | q23, job, dev | "Who meets every must-have except AWS?" named Adrian Velmore and missed Nguyễn Minh Khôi. | The needed evidence was in the prompt; the model rejected the resume without giving a reason. | One verdict per requirement, combined in code. |
| 3 | q31, unanswerable, dev | The text says the resume does not state the fact, but `answerable` is true. | The model contradicts itself and the code trusts the flag. | A second check when the text says the fact is not stated. |
| 4 | p19 scan, dev; p35, extra | Job end date 2012-12 instead of 2014-12; "June 2026" returned as 2026. | Copying errors: the quotes have the right dates. | Compare dates with the entry's own quote. |
| 5 | p19 scan, dev; p31, extra | School "Duyên Hải" read as "Duy Hải"; "trùng" (double) read as "trứng" (egg). | Misread image. The quote check uses the same transcription. | Read scans twice and flag differences. |
| 6 | p09 scan, unlabelled; p30, extra | Nine skills returned as three; "Flutter, Dart" as one. | Table rows or lines were taken as items. | Split at commas in code. |
| 7 | q24, job, test | Correct answer (no PostgreSQL), but the citations do not support it. Citation precision is still 1.00. | The model altered the one useful quote, so code dropped it. | Retry the match without the added title. |
| 8 | p30, extra | A club role under "Hoạt động" (activities) returned as a job: 5 wrong values. | The prompt has no rule for activities; on p31 and p34 the model left them out. | State the rule in the prompt. |

**Pattern.** Errors 1, 2, 3 and 7 are about something a resume does *not* say. A quote can prove that a fact is
present, not that it is missing. Retrieval caused none of the failed questions (1 to 3).

## 7. Limitations

- **Labels.** AI drafted all labels and questions. One person, the author, reviewed them; a mistake shared with
  the drafts can still go unnoticed.
- **String scoring.** A correct answer in unexpected words can fail, and a wrong one with the expected strings can pass.
- **Synthetic data.** 19 of the 25 resumes come from one Typst file with 13 designs, the other 6 from RenderCV themes. The
  harder images are only six and still digital renders, not camera photos. Expect lower scores on real resumes.
- **Small test split** (6 resumes, 16 questions): one error moves a score by several points.
- **Extra names are not penalised** in job-description answers.
- **Run-to-run variation.** Shipped was asked twice and q12 changed (F1 0.67, then 1.00); everything else ran once.
  The intervals do not cover this.
- **Scale.** QA was tried on 25 resumes only; prompt size and cost per question grow with the pool.
