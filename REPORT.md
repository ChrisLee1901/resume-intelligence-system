# Resume Intelligence System: report

Scores, token costs and latency come from `metrics.json`, which `python run.py eval --labels labels/ --output
metrics.json` rebuilds from recorded API responses without a key. Brackets are 95% bootstrap intervals.

## 1. Architecture and choices

```
file     -> page text (PyMuPDF) -> one Gemini call -> JSON + transcription of scans -> passages, index
question -> names people?  yes: read their resumes whole
                           no:  a small call turns it into conditions; code drops the
                                resumes that fail them; read the rest whole
         -> one Gemini call: verdict per resume, then answer -> code checks quotes, cites
```

Extraction and answers use `gemini-3.5-flash-lite`; embeddings use `gemini-embedding-2`.

| Choice | Why |
|---|---|
| The model reads the file itself; no OCR engine | One path for text PDFs, scans, photos and multi-column pages. The same call transcribes scanned pages for search and citation. |
| Code repairs what it can check | A date is compared with the entry's own quote; rows of skills are split; role and technology lines have fields of their own. |
| Conditions checked by code before reading | "Has no phone number" or "PostgreSQL and no AWS" is a lookup, on which the model was unreliable. Fewer resumes also cost less. |
| A verdict per resume before the answer | The model looks at each candidate before it names any. |
| Code builds the citations | A quote is kept only if it is found in that resume, and is replaced by the page's own words. On a scan it is compared with the model's transcription. |

If no resume passes, or the conditions cannot decide, it reads from every resume as version 1.1 did: BM25 fused with
embeddings, up to 8 passages each. Of the 32 main questions, 21 name a person and need one call; 11 need two, of which
10 read 2 to 12 of the 25 resumes and one reads from all.

**Cost and latency.** Token counts times paid list prices: 25 resumes cost USD 0.109, embeddings about USD 0.006 and
32 questions USD 0.052 (0.218 in version 1.1). Scaled to 30 resumes, extraction and indexing cost about USD 0.14. Median
model time was 4.5 s per resume (maximum 11.5 s) and 2.3 s per question (maximum 10.3 s), without failed attempts and
waiting for rate limits.

## 2. Data and labelling

**Main set.** 25 synthetic resumes: an AI model wrote the people and their text, and code rendered them. 21 are in
English, 4 in Vietnamese; 13 are text PDFs, 6 image-only PDFs and 6 JPG/PNG images, with one or more columns. Scans and
photos are simulated in code (skew, blur, noise, shadow, compression). Sources: `data/ATTRIBUTION.md`.

**Extraction labels** cover 14 of them (8 dev, 6 test). Two independent AI passes agreed on all 530 units. Both used the
same kind of model and guide and were kept apart by instructions only, so this shows consistency, not accuracy. The author then
reviewed the labels.

**Extra set**, scored for extraction only: *p26 to p29*, simple text PDFs, and *p30 to p35*, harder images (narrow
sidebars, dense text, a phone screenshot). AI wrote and labelled them and the author reviewed the labels. The layouts of
p30 to p35 follow patterns in 20 real resumes the author collected, which are not in the repository and were not sent
to the Gemini API; an AI assistant (Claude) saw low-resolution thumbnails of them, for layout only.

**Questions.** 32, split evenly into dev and test: 8 on one candidate, 8 lists, 4 comparisons, 4 on the job description
and 8 unanswerable. One AI agent wrote them, a second checked them and the author reviewed them.

**Holdout.** *p36 to p41* (three images, a scan, a photographed PDF, a text PDF), made and labelled by AI like p30 to p35,
and 20 of 40 later questions over the 25 resumes; the other 20 were for tuning. No person has reviewed these labels and
questions.

**Use of the splits.** Version 1.1 was tuned on dev only (`docs/tuning.md`). The second round chose its changes on dev, p30 to
p32 and the tuning questions, but the errors of test and p30 to p35 had been read before it. **Only the holdout is
clean**: it was run once, after the code was frozen.

## 3. How the metrics are computed

No LLM is used as a judge, so no judge was validated by hand. Every score is a rule in
`ris/metrics.py`. Definitions are in `metrics.json`.

- **Extraction precision, recall, F1.** Each field value counts once; list entries are paired by their number of equal
  fields. *Strict* needs equal text after normalising case, spaces, dashes, quotes, bullets and separators in degrees.
  *Relaxed* also accepts text with character similarity of at least 0.8, but dates, e-mail and phone stay strict.
  *Micro* pools all values; *macro* averages the 18 fields.
- **Recall@K, MRR@10.** Recall@K is the share of a question's source pages among the first K distinct (resume, page)
  pairs; MRR uses the rank of the first source page.
- **Answer accuracy** (non-list questions). The answer must contain a string from every accepted group and no rejected
  string. A refusal is wrong. **List** scores compare the people cited or named in full with the expected set.
- **Citation precision** is the share of cited pages that are labelled sources, whatever the quote says;
  **recall** is the share of source resumes with at least one correct page cited.
- **Correct refusal** is the share of unanswerable questions declined; **false refusal**, of answerable ones.
- **Intervals** are 95% percentile bootstraps (1,000 resamples). [1.00, 1.00] only means no error in that sample.

## 4. Results

**Extraction, F1** (v1.1 is the version before the second round of changes; its scores are from `metrics.json` at
tag `v1.1`, the holdout's from `eval`; italics: extra set)

| | Resumes/values | v1.1 strict micro | Strict micro | Strict macro | Relaxed micro |
|---|---|---|---|---|---|
| **Holdout p36-p41** | 6 / 306 | 0.856 [0.81, 0.91] | **0.948 [0.91, 0.99]** | 0.934 [0.88, 0.97] | 0.977 [0.96, 0.99] |
| Main set, all | 14 / 527 | 0.987 [0.97, 1.00] | 0.996 [0.99, 1.00] | 0.995 [0.99, 1.00] | 1.000 [1.00, 1.00] |
| Main set, test | 6 / 211 | 0.991 [0.97, 1.00] | 0.995 [0.99, 1.00] | 0.995 [0.99, 1.00] | 1.000 [1.00, 1.00] |
| Text PDF | 5 / 226 | 1.000 [1.00, 1.00] | 1.000 [1.00, 1.00] | 1.000 [1.00, 1.00] | 1.000 [1.00, 1.00] |
| Scanned PDF | 4 / 154 | 0.968 [0.92, 1.00] | 0.994 [0.98, 1.00] | 0.994 [0.98, 1.00] | 1.000 [1.00, 1.00] |
| Image | 5 / 147 | 0.986 [0.96, 1.00] | 0.993 [0.98, 1.00] | 0.992 [0.97, 1.00] | 1.000 [1.00, 1.00] |
| *Text p26-p29* | 4 / 112 | 0.991 [0.98, 1.00] | **0.977 [0.93, 1.00]** | 0.981 [0.94, 1.00] | 0.977 [0.93, 1.00] |
| *Images p30-p35* | 6 / 227 | 0.908 [0.87, 0.97] | 0.967 [0.94, 0.99] | 0.975 [0.96, 0.99] | 0.989 [0.98, 1.00] |

The main set was partly used for tuning; expect scores nearer the holdout's on new resumes. Strict micro precision and
recall are 0.945 and 0.951 on the holdout. **p26 to p29 got worse** (error 2). The model's quotes are also copied less
exactly than in version 1.1: 0.87 of them are found on the page.

**Retrieval** (ranking only. The new method uses it when it reads from every resume. List Recall@5 cannot exceed 0.88)

| | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|---|---|
| Non-list, all | 16 | 0.65 [0.44, 0.84] | 0.81 [0.65, 0.96] | 0.86 [0.71, 1.00] | 0.98 [0.94, 1.00] | 0.88 [0.74, 1.00] |
| Non-list, test | 8 | 0.79 [0.58, 0.94] | 0.96 [0.88, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| List, all | 8 | 0.23 [0.13, 0.34] | 0.50 [0.32, 0.69] | 0.63 [0.45, 0.82] | 0.79 [0.59, 0.96] | 0.92 [0.75, 1.00] |
| List, test | 4 | 0.18 [0.04, 0.29] | 0.47 [0.23, 0.81] | 0.64 [0.34, 0.90] | 0.78 [0.44, 1.00] | 0.83 [0.50, 1.00] |

**Question answering.** *Old method* is version 1.1's (every resume read), on the same new extraction.

| | Main 32, shipped | **Holdout 20, shipped** | Holdout 20, old method |
|---|---|---|---|
| Answer accuracy | 1.00 [1.00, 1.00], n=16 | 1.00 [1.00, 1.00], n=9 | 1.00 [1.00, 1.00], n=9 |
| List precision | 1.00 [1.00, 1.00], n=8 | 1.00 [1.00, 1.00], n=7 | 0.86 [0.57, 1.00], n=7 |
| List recall | 1.00 [1.00, 1.00], n=8 | 0.95 [0.86, 1.00], n=7 | 0.81 [0.52, 1.00], n=7 |
| List F1 | 1.00 [1.00, 1.00], n=8 | 0.97 [0.91, 1.00], n=7 | 0.83 [0.54, 1.00], n=7 |
| Citation precision | 1.00 [1.00, 1.00], n=24 | **0.81 [0.62, 1.00]**, n=16 | 0.88 [0.69, 1.00], n=16 |
| Citation recall | 1.00 [1.00, 1.00], n=24 | **0.79 [0.58, 0.96]**, n=16 | 0.85 [0.67, 1.00], n=16 |
| Correct refusal | 1.00 [1.00, 1.00], n=8 | 1.00 [1.00, 1.00], n=4 | 0.75 [0.25, 1.00], n=4 |
| False refusal | 0.00 [0.00, 0.00], n=24 | 0.00 [0.00, 0.00], n=16 | 0.00 [0.00, 0.00], n=16 |
| USD per question | 0.0016 | 0.0028 | 0.0071 |

Dev and test of the main 32 are both 1.00 on every score, but these are not unseen questions (section 2). On the holdout,
**citations are worse than before** (error 3). One change to citations was made after the holdout run: it fixes a dev
question and leaves the holdout scores as they were.

## 5. Task 2: improvement experiments

**Weakest point of the baseline: retrieval for list questions.** The baseline ranks with BM25, sends the 10 best passages
overall and has the answer written before the verdicts. Recall@5 is 0.50 on list questions and 0.81 on the others; the
passages sent hold 0.61 and 0.96 of the source pages. Ten passages cannot cover a list that spans up to 16 pages.

The next three rows each change one thing in the baseline; rows in italics are references. All 32 questions; *Refusal* is
correct/false, *Citation* precision/recall, *USD* for all questions, *s* the mean seconds per question.

| Configuration | Change | List F1 | Answer acc. | Refusal | Citation | USD | s |
|---|---|---|---|---|---|---|---|
| Baseline | none | 0.62 | 0.69 | 1.00/0.08 | 0.89/0.81 | 0.046 | 3.2 |
| Hybrid | embeddings added to ranking | 0.83 | 0.75 | 1.00/0.00 | 1.00/0.89 | 0.042 | 3.2 |
| Per resume | opening + 2 best of every resume | 0.78 | 0.75 | 0.75/0.04 | 0.92/0.87 | 0.144 | 3.6 |
| Verdict first | verdicts before the answer | 0.62 | 0.81 | 0.88/0.04 | 0.92/0.81 | 0.045 | 4.2 |
| *Read all (v1.1's method)* | *all three, up to 8 per resume* | 0.99 | 0.81 | 0.88/0.00 | 1.00/0.95 | 0.213 | 3.9 |
| **Shipped** | read all + conditions checked by code | 1.00 | 1.00 | 1.00/0.00 | 1.00/1.00 | 0.052 | 3.7 |
| *All passages* | *read all, without selection* | 0.97 | 0.81 | 0.88/0.00 | 0.99/0.95 | 0.233 | 6.5 |
| *Shipped, repeated* | *none (run-to-run noise)* | 1.00 | 1.00 | 1.00/0.00 | 0.96/0.96 | 0.052 | 5.7 |

One question moves list F1 or refusal by up to 0.13 and accuracy by 0.06, so one question is not evidence. Latency does
not rank the rows: the same shipped requests took 3.7 s and 5.7 s in two runs.

- **Hybrid helped lists:** passages that BM25 left out reached the prompt. The limit of 10 stays, so a list of 12 people is
  only half complete, and one list lost a person (q13).
- **Per resume found more people but added wrong ones**, and lost two refusals (q29, q31).
- **Verdict first fixed two comparisons** (q18, q19) where the model had the right figures and drew the wrong conclusion.
  It cannot add missing passages, so lists did not improve.
- **Read all** has nearly complete lists at 4.7 times the baseline's cost. It fails q22, q23, q24 and q31 with the evidence in
  the prompt. Version 1.1 itself, on older transcriptions, got q22 and q24 right (list F1 0.96, accuracy 0.94, refusal 0.88).
- **Shipped fixes those four and q09 at a quarter of the cost of read all.** The main 32 were partly used to choose it,
  so the holdout is the evidence: 1 wrong question against 3, a small difference, at 2.5 times lower cost.

Checking conditions on extracted fields follows S-RAG (arXiv 2511.08505); showing the model what the search did *not*
find follows AbsenceBench (arXiv 2506.11440). Six earlier variants that kept the method were not clearly better than
version 1.1. Details: `docs/experiments.md`, `docs/improvement-log.md`.

## 6. Error analysis

More in `docs/errors.md`. Holdout errors were read after the run and changed nothing, apart from the citation change above.

| # | Where | What happened | Cause | Possible fix (untested) |
|---|---|---|---|---|
| 1 | h07, list, holdout | "Who lives in Canada?" misses one of three people. | The condition was "phone contains +1 or Canada". This resume has no phone number, so code dropped it before the model read it. | Give the model one line on every dropped resume. |
| 2 | p26, extra | A club role printed under work experience is left out: 5 values. | Probably the new prompt line about clubs, applied too widely. The same line fixed p30. | Return the section heading and decide in code. |
| 3 | h01, h02, h11, holdout; t01 | Right answers without a citation. | They are about something missing, so there is no line to quote. | Cite the page that was checked. |
| 4 | p36, holdout | Two projects missing. | They stand under "Đề tài, sáng kiến" (topics, initiatives); probably not taken as projects. | Name such headings in the prompt. |
| 5 | p40 photo, p38, p30 | "Nam Đình" read as "Nam Định", "Đà Rằng" as "Đà Rẵng", "Sổ" as "Số". | Misread accents. The quote check uses the same transcription. | Read twice and flag differences. |
| 6 | p38, p39, p40, holdout | An expiry date returned as the issue date; a single date returned as start and end. | The date check only sees that the date is in the quote. | Rules for "exp." and single dates. |

**Pattern.** In version 1.1 most failed questions were about something a resume does *not* say. Checking this in code
fixed them, but moved the risk: a wrong condition now removes a person silently (error 1).

## 7. Limitations

- **Labels.** AI drafted all labels and questions. One person, the author, reviewed them, except the holdout and the 40 later
  questions, which no person has reviewed; a mistake shared with the drafts can go unnoticed.
- **String scoring.** A correct answer in unexpected words can fail, and a wrong one with the expected strings can pass.
  Extra names in job-description answers are not penalised.
- **Synthetic data.** 19 of the 25 resumes come from one Typst file with 13 designs, 6 from RenderCV themes; the other sets
  are digital renders too. Expect lower scores on real resumes.
- **Small samples** (holdout: 6 resumes, 20 questions over resumes used before): one error moves a score by several points.
- **Scale.** Tried on 25 resumes only. Cost per question now grows with the number of people who pass, but a question that
  no condition can narrow still reads from every resume.
