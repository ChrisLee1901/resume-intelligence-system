# Resume Intelligence System: report

Scores, token costs and latency come from `metrics.json`, which `python run.py eval --labels labels/ --output
metrics.json` rebuilds from recorded API responses without a key. Brackets are 95% bootstrap intervals.

**Author's work.** By the author's own account, they proposed the system's architecture and set its requirements (a hybrid
RAG, and a second round that changes the method instead of the prompt), collected 20 real resumes as a layout reference,
wrote the job description, typed the main-set extraction labels and labelled the holdout resumes by hand. As the brief
allows, AI tools were used for code, synthetic data, label and question drafts and documents (`AI_USAGE.md`).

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
| The model reads the file itself; no OCR engine | One path for text PDFs, scans, photos and multi-column pages; it also transcribes scans for search and citation. |
| Code repairs what it can check | Dates are compared with the entry's quote; rows of skills are split; role and technology lines get their own fields. |
| Conditions checked by code before reading | "Has no phone number" is a lookup, on which the model was unreliable. Fewer resumes also cost less. |
| A verdict per resume before the answer | The model looks at each candidate before it names any. |
| Code builds the citations | A quote is kept only if found in that resume (on scans, in the transcription), in the page's own words. |

If no resume passes, or the conditions cannot decide, it reads from every resume: BM25 fused with embeddings (RRF), up to
8 passages each. Of the 32 main questions, 21 name a person and need one call; 11 need two.

**Cost and latency** (paid list prices). 25 resumes cost USD 0.109, embeddings about 0.010, 32 questions 0.069 (0.222 with
version 1.1's method). Extraction and indexing of 30 resumes cost about **USD 0.14**. Median model time was 4.5 s per
resume (maximum 11.5 s) and 3.2 s per question (maximum 8.7 s), without failed attempts and rate-limit waits.

## 2. Data and labelling

**Main set.** 25 synthetic resumes (AI wrote the people and text, code rendered them): 21 English, 4 Vietnamese; 13 text
PDFs, 6 image-only PDFs, 6 JPG/PNG; one or more columns. Scans and photos are simulated in code (skew, blur, noise,
shadow, compression). Sources: `data/ATTRIBUTION.md`.

**Extraction labels** cover 10 of them (5 dev, 5 test). The author states that they read each resume and typed the labels
by hand. An AI draft existed beforehand and the typed file is identical to it in all 374 values, so this is not an
independent labelling.

**Questions.** 32, half dev and half test: 8 on one candidate, 8 lists, 4 comparisons, 4 on the job description, 8
unanswerable. AI wrote and cross-checked them; the author reviewed them. The author then wrote a new
`job_description.md`; the answers to the 10 questions that depend on it (q21-q24, t11-t13, h11-h13) were redone by AI
from the resumes, before the system was run on the new file, and have not been reviewed by a person.

**Other sets.** *p26-p29* (simple text PDFs) and *p30-p35* (narrow sidebars, dense text, a phone screenshot), scored for
extraction only: AI-made, labels reviewed by the author. p30-p35 follow layout patterns of the 20 real resumes, which are
not in the repository and were not sent to the Gemini API (an AI assistant saw low-resolution thumbnails). *Holdout*:
p36-p41 (three images, a scan, a photographed PDF, a text PDF) and 20 of 40 later questions (20 were for tuning), AI-made.
The author's separate hand labels of p36-p41 give the same string for 229 of 338 values; an AI assistant judged the rest
to be format differences, except two slips in the hand labels.

**Splits.** Version 1.1 was tuned on dev only. The second round chose its changes on dev, p30-p32 and the tuning questions,
after the errors of test and p30-p35 had been read. The holdout was run once after the code was frozen, and **run again**
with the new job description and new h11-h13 answers; the code did not change, but its errors had been read by then.

## 3. How the metrics are computed

No LLM judge; every score is a rule in `ris/metrics.py` (definitions in `metrics.json`).

- **Extraction.** Each field value counts once; list entries are paired by their number of equal fields. *Strict* needs
  equal text after normalising case, spaces, dashes, quotes, bullets and degree separators. *Relaxed* also accepts
  character similarity of at least 0.8 (not for dates, e-mail, phone). *Micro* pools values; *macro* averages 18 fields.
- **Recall@K, MRR@10.** Share of a question's source pages in the first K distinct (resume, page) pairs; rank of the first.
- **Answer accuracy** (non-list): a string from every accepted group and no rejected string; a refusal is wrong. **List**
  scores compare the people cited or named in full with the expected set.
- **Citation precision**: cited pages that are labelled sources; **recall**: source resumes with a correct page cited.
  **Correct / false refusal**: share of unanswerable / answerable questions declined.

## 4. Results

**Extraction, F1** (v1.1: before the second round, from tag `v1.1`; italics: extra set)

| | Resumes/values | v1.1 strict micro | Strict micro | Strict macro | Relaxed micro |
|---|---|---|---|---|---|
| **Holdout p36-p41** | 6 / 306 | 0.856 [0.81, 0.91] | **0.948 [0.91, 0.99]** | 0.934 [0.88, 0.97] | 0.977 [0.96, 0.99] |
| Main set, all | 10 / 372 | 0.995 [0.98, 1.00] | 0.997 [0.99, 1.00] | 0.998 [0.99, 1.00] | 1.000 [1.00, 1.00] |
| Main set, test | 5 / 161 | - | 0.994 [0.98, 1.00] | 0.994 [0.98, 1.00] | 1.000 [1.00, 1.00] |
| Text PDF | 4 / 176 | - | 1.000 [1.00, 1.00] | 1.000 [1.00, 1.00] | 1.000 [1.00, 1.00] |
| Scanned PDF | 2 / 73 | - | 0.986 [0.98, 1.00] | 0.986 [0.97, 1.00] | 1.000 [1.00, 1.00] |
| Image | 4 / 123 | - | 1.000 [1.00, 1.00] | 1.000 [1.00, 1.00] | 1.000 [1.00, 1.00] |
| *Text p26-p29* | 4 / 112 | 0.991 [0.98, 1.00] | **0.977 [0.93, 1.00]** | 0.981 [0.94, 1.00] | 0.977 [0.93, 1.00] |
| *Images p30-p35* | 6 / 227 | 0.908 [0.87, 0.97] | 0.967 [0.94, 0.99] | 0.975 [0.96, 0.99] | 0.989 [0.98, 1.00] |

The main set was partly used for tuning; expect scores nearer the holdout's on new resumes (precision 0.945, recall
0.951). p26-p29 got worse (error 2), and 0.87 of the model's quotes are found on the page, fewer than in version 1.1.

**Retrieval** (ranking only, used when it reads from every resume; list Recall@5 cannot exceed 0.88)

| | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|---|---|
| Non-list, all | 16 | 0.52 [0.28, 0.75] | 0.77 [0.58, 0.92] | 0.81 [0.62, 0.97] | 0.95 [0.88, 1.00] | 0.76 [0.60, 0.91] |
| Non-list, test | 8 | 0.66 [0.38, 0.91] | 0.91 [0.72, 1.00] | 0.94 [0.81, 1.00] | 0.97 [0.91, 1.00] | 0.94 [0.81, 1.00] |
| List, all | 8 | 0.23 [0.13, 0.34] | 0.50 [0.32, 0.69] | 0.63 [0.45, 0.82] | 0.79 [0.59, 0.96] | 0.92 [0.75, 1.00] |
| List, test | 4 | 0.18 [0.04, 0.29] | 0.47 [0.23, 0.81] | 0.64 [0.34, 0.90] | 0.78 [0.44, 1.00] | 0.83 [0.50, 1.00] |

**Question answering** (*old method*: version 1.1's, every resume read, on the same new extraction)

| | Main 32, shipped | **Holdout 20, shipped** | Holdout 20, old method |
|---|---|---|---|
| Answer accuracy | 0.88 [0.69, 1.00], n=16 | 0.89 [0.67, 1.00], n=9 | 0.89 [0.67, 1.00], n=9 |
| List precision | 1.00 [1.00, 1.00], n=8 | 1.00 [1.00, 1.00], n=7 | 0.86 [0.57, 1.00], n=7 |
| List recall | 1.00 [1.00, 1.00], n=8 | 0.90 [0.76, 1.00], n=7 | 0.81 [0.52, 1.00], n=7 |
| List F1 | 1.00 [1.00, 1.00], n=8 | 0.94 [0.86, 1.00], n=7 | 0.83 [0.54, 1.00], n=7 |
| Citation precision | 0.96 [0.88, 1.00], n=24 | 0.88 [0.69, 1.00], n=16 | 0.88 [0.69, 1.00], n=16 |
| Citation recall | 0.94 [0.83, 1.00], n=24 | 0.83 [0.65, 0.98], n=16 | 0.76 [0.56, 0.93], n=16 |
| Correct refusal | 1.00 [1.00, 1.00], n=8 | 1.00 [1.00, 1.00], n=4 | 1.00 [1.00, 1.00], n=4 |
| False refusal | 0.00 [0.00, 0.00], n=24 | 0.00 [0.00, 0.00], n=16 | 0.06 [0.00, 0.19], n=16 |
| USD per question | 0.0021 | 0.0030 | 0.0072 |

Dev and test of the main 32 both have accuracy 0.88 and list F1 1.00; these are not unseen questions. One change to
citations was made after the first holdout run: it fixes a dev question and left the holdout scores as they were.

## 5. Task 2: improvement experiments

**Weakest point of the baseline: retrieval for list questions.** It ranks with BM25, sends the 10 best passages and writes
the answer before the verdicts. Recall@5 is 0.50 on list questions and 0.77 on the others; the passages sent hold 0.61 and
0.91 of the source pages. Ten passages cannot cover a list that spans up to 16 pages.

The next three rows each change one thing in the baseline; italic rows are references. All 32 questions. *Refusal*:
correct/false; *Citation*: precision/recall; *s*: mean seconds per question.

| Configuration | Change | List F1 | Answer acc. | Refusal | Citation | USD | s |
|---|---|---|---|---|---|---|---|
| Baseline | none | 0.60 | 0.62 | 1.00/0.04 | 0.83/0.71 | 0.055 | 2.7 |
| Hybrid | embeddings added to ranking | 0.83 | 0.75 | 1.00/0.00 | 0.85/0.84 | 0.053 | 2.3 |
| Per resume | opening + 2 best of every resume | 0.82 | 0.75 | 0.88/0.00 | 0.88/0.86 | 0.158 | 2.6 |
| Verdict first | verdicts before the answer | 0.62 | 0.75 | 1.00/0.08 | 0.83/0.75 | 0.055 | 3.1 |
| *Read all (v1.1)* | *all three, up to 8 per resume* | 0.99 | 0.94 | 0.88/0.00 | 0.94/0.95 | 0.222 | 3.2 |
| **Shipped** | read all + conditions checked by code | 1.00 | 0.88 | 1.00/0.00 | 0.96/0.94 | 0.069 | 3.5 |
| *All passages* | *read all, without selection* | 0.98 | 0.81 | 0.88/0.00 | 0.89/0.89 | 0.243 | 3.6 |
| *Shipped, repeated* | *run-to-run noise* | 1.00 | 0.88 | 1.00/0.00 | 0.96/0.94 | 0.068 | 3.7 |

One question moves list F1 or refusal by up to 0.13 and accuracy by 0.06, so one question is not evidence.

- **Hybrid helped lists:** passages BM25 left out reached the prompt. The limit of 10 stays, so the 12-person list (q12) is
  still far from complete, and one list lost a person (q13).
- **Per resume raised several lists** but lost a refusal (q31), at 2.9 times the baseline's cost.
- **Verdict first fixed two comparisons** (q18, q19). It cannot add missing passages, so lists barely changed.
- **Read all** has nearly complete lists at 4.0 times the baseline's cost and is **more accurate than the shipped method on
  the main 32** (0.94 against 0.88). It loses a refusal (q31).
- **Shipped** has complete lists at under a third of the cost of read all, and misses q21 and q22. On the holdout both have
  accuracy 0.89; shipped has list F1 0.94 against 0.83 at 2.4 times lower cost.

Checking conditions on extracted fields follows S-RAG (arXiv 2511.08505); showing the model what the search did *not* find
follows AbsenceBench (arXiv 2506.11440). Details: `docs/experiments.md`, `docs/improvement-log.md`.

## 6. Error analysis

More in `docs/errors.md`.

| # | Where | What happened | Cause | Possible fix (untested) |
|---|---|---|---|---|
| 1 | h07, holdout | "Who lives in Canada?" misses one of three. | Code dropped a resume with no phone number: the condition was "phone contains +1 or Canada". | Give the model one line per dropped resume. |
| 2 | p26, extra | A club role under work experience is left out (5 values). | Probably a new prompt line about clubs, applied too widely. | Decide from the section heading in code. |
| 3 | h01, h02, t01 | Right answers without a citation. | They are about something missing. | Cite the page that was checked. |
| 4 | p36, holdout | Two projects missing. | Heading "Đề tài, sáng kiến" not taken as projects. | Name such headings in the prompt. |
| 5 | p40, p38, p30 | "Nam Đình" read as "Nam Định" and similar. | Misread accents; the quote check uses the same transcription. | Read twice and flag differences. |
| 6 | p38-p40 | Expiry date returned as issue date; one date as start and end. | The check only sees that the date is in the quote. | Rules for "exp." and single dates. |
| 7 | q22, main | Every must-have: names Holloway, misses Minh Khôi. | Both passed the filter; the model rejected the second. | Check each must-have in code. |
| 8 | q21, main | Best candidate: Holloway, expected Minh Khôi. | Both meet all six; the winner depends on counting a side project or bare skill as partial. | State that rule in the job description. |
| 9 | h08, holdout | Gives breaks of 14 and 8 months, calls the 8-month one longer. | The comparison contradicts its own figures. | Compare dates in code. |
| 10 | t11, tuning | Names Python as unmet, not Kubernetes. | Kubernetes is only in the skills list, which the gold does not count. | As 8. |
| 11 | h04, holdout | Names four of six people who started their job in 2023. | Not analysed. | - |

**Pattern.** In version 1.1 most failures were about something a resume does *not* say. Checking this in code fixed them,
but a wrong condition now removes a person silently (error 1).

## 7. Limitations

- **Labels.** The scored labels and all questions started as AI drafts, so a mistake shared with the drafts can go unnoticed.
  No person reviewed the 40 later questions or the redone job-description answers.
- **String scoring.** A correct answer in unexpected words can fail and a wrong one with the expected strings can pass;
  extra names in job-description answers are not penalised.
- **Synthetic data.** 19 of the 25 resumes come from one Typst file with 13 designs, 6 from RenderCV themes. Expect lower
  scores on real resumes.
- **Small samples** (holdout: 6 resumes, 20 questions): one error moves a score by several points.
- **Scale.** Tried on 25 resumes only; a question no condition can narrow still reads from every resume.
