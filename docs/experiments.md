# Task 2 experiments

Model `gemini-3.5-flash-lite`, 32 questions (16 dev, 16 test): 8 list, 16 other answerable, 8 unanswerable. All scores,
tokens, costs and times are in `metrics.json` under `experiments` and are reproduced by `run.py eval`.

The experiments were first run for version 1.1 and run again after the second round of changes (`docs/improvement-log.md`),
because the new transcriptions change every prompt. The numbers here are those of the new run. The first run is in
this file at tag `v1.1`. On 2026-12-31 the job description and the answers to 10 questions changed and everything was run
again, the holdout included; all numbers below are from that run.

## Weakest point of the baseline

Baseline: BM25 ranking, the 10 best passages of all resumes (plus every passage of a candidate named in the
question), answer written before the verdicts. These numbers need no model answer: they come from the ranking and the
passage selection over the 24 answerable questions. List questions are where retrieval fails:

| Questions | Source pages among the passages sent, all / dev / test |
|---|---|
| 8 list questions | 0.61 / 0.64 / 0.58 |
| 16 other answerable questions | 0.91 / 0.88 / 0.94 |

Recall@5 on the BM25 ranking is 0.50 for list questions (dev 0.50, test 0.49) and 0.77 for the others (dev 0.63,
test 0.91). No ranking can give more than 0.88 on list questions, because some have more than 5 source pages
(`retrieval_facts` in `metrics.json`). A top 10 over all resumes cannot hold a list that spans more pages than it has room
for, and it gives no passage to a resume that ranks low. On q12 none of the 4 source pages is sent, on q09 5 of 16.

## Before and after

`hybrid`, `per_resume` and `verdict` each change one thing in `baseline`: the ranking (BM25 plus embeddings), the
selection (from every resume its opening passage and its 2 best others, instead of the 10 best overall), and the reply
order (a verdict per resume before the answer; same prompt). `read_all` is what `ask` did in version 1.1: hybrid ranking, up
to 8 passages per resume, verdicts first. `shipped` is what `ask` does now: read_all, but only over the resumes a question
can be about, each read whole. `all_pages` is read_all without a retrieval filter, for reference. `shipped_run1` is shipped
asked a second time.

Scores are "all / dev". Tokens, calls and USD are for all 32 questions; seconds are per question.

| Config | List F1 | QA accuracy | Correct refusal | False refusal | Recall@5, not list | Recall@5, list | Context recall | Tokens in / out | Calls | USD | Mean s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `baseline` | 0.60 / 0.78 | 0.62 / 0.62 | 1.00 / 1.00 | 0.04 / 0.00 | 0.77 / 0.63 | 0.50 / 0.50 | 0.81 / 0.80 | 111,881 / 8,642 | 32 | 0.055 | 2.7 |
| `hybrid` | 0.83 / 0.87 | 0.75 / 0.75 | 1.00 / 1.00 | 0.00 / 0.00 | 0.81 / 0.69 | 0.63 / 0.62 | 0.89 / 0.88 | 104,223 / 8,829 | 32 | 0.053 | 2.3 |
| `per_resume` | 0.82 / 0.95 | 0.75 / 0.75 | 0.88 / 0.75 | 0.00 / 0.00 | 0.77 / 0.63 | 0.50 / 0.50 | 0.98 / 0.99 | 377,640 / 18,080 | 33 | 0.158 | 2.6 |
| `verdict` | 0.62 / 0.78 | 0.75 / 0.75 | 1.00 / 1.00 | 0.08 / 0.08 | 0.77 / 0.63 | 0.50 / 0.50 | 0.81 / 0.80 | 114,848 / 8,405 | 33 | 0.055 | 3.1 |
| `shipped` | 1.00 / 1.00 | 0.88 / 0.88 | 1.00 / 1.00 | 0.00 / 0.00 | 0.81 / 0.69 | 0.63 / 0.62 | 1.00 / 1.00 | 151,770 / 9,237 | 43 | 0.069 | 3.5 |
| `read_all` | 0.99 / 0.99 | 0.94 / 0.88 | 0.88 / 0.75 | 0.00 / 0.00 | 0.81 / 0.69 | 0.63 / 0.62 | 1.00 / 1.00 | 619,776 / 14,425 | 32 | 0.222 | 3.2 |
| `all_pages` | 0.98 / 0.99 | 0.81 / 0.75 | 0.88 / 0.75 | 0.00 / 0.00 | 0.81 / 0.69 | 0.63 / 0.62 | 1.00 / 1.00 | 677,477 / 16,046 | 32 | 0.243 | 3.6 |
| `shipped_run1` | 1.00 / 1.00 | 0.88 / 0.88 | 1.00 / 1.00 | 0.00 / 0.00 | 0.81 / 0.69 | 0.63 / 0.62 | 1.00 / 1.00 | 152,515 / 9,005 | 43 | 0.068 | 3.7 |

One question moves list F1 by up to 0.13 on all and 0.25 on dev, accuracy by 0.06 and 0.13, and refusal by 0.13 and
0.25. USD covers the answer requests at the paid price, not embeddings.

Do not rank the configurations by latency: all means lie between 2.3 and 3.7 s, and each is one recorded run.

What `run.py eval` costs with nothing recorded (`--live`), embeddings not included: 442 generate calls for USD 1.63. Of
these, 78 calls and USD 0.22 are the system's own scores (35 extractions, 43 calls for the 32 questions). The rest are the
experiments, the extraction by the version 1.1 prompt, and the 40 later questions under two methods.

## Questions whose result changed against the baseline

List questions show F1, the others 1 (right) or 0 (wrong). The baseline is not fully right on q09, q10, q11, q12, q15 and q16 (lists),
q18, q19, q21, q22, q23 and q24.

| Config | Better | Worse |
|---|---|---|
| `hybrid` | q09 0.59 → 0.67, q10, q11 0.67 → 1, q12 0 → 0.18, q15 0.86 → 1, q16, q19, q22 0 → 1 | q13 1 → 0.80 |
| `per_resume` | q09 0.59 → 1, q10 0.67 → 0.75, q11 0.67 → 0.80, q12, q16 0 → 0.50, q15 0.86 → 1, q19, q22 0 → 1 | q31 1 → 0 |
| `verdict` | q10 0.67 → 0.86, q18, q19 0 → 1 | none |
| `read_all` | q09 0.59 → 0.96, q10, q11, q12, q15, q16 → 1; q18, q19, q22, q23, q24 0 → 1 | q31 1 → 0 |
| `all_pages` | q09 0.59 → 0.96, q10, q11, q15, q16 → 1, q12 0 → 0.89; q18, q19, q24 0 → 1 | q31 1 → 0 |
| `shipped` | q09, q10, q11, q12, q15, q16 → 1; q18, q19, q23, q24 0 → 1 | none |

`shipped_run1` has the same outcome as `shipped` on every question. The number of citations differs on q03, q06, q09, q10,
q11 and q13.

## Why each change helped or did not

Checked by replaying the recorded answers and the passages in each prompt. Explanations not proven by them are marked
as hypotheses.

- **`hybrid` helps lists; the limit of 10 passages stays (verified).** q10, q11, q15 and q16 become complete because passages
  the baseline left out reach the prompt. q09 has 12 matching people and finds 6. On q13 the passage of one of three
  people is pushed out. q19 and q22 also become right; why is not shown.
- **`per_resume` finds more people and adds wrong ones (verified).** All resumes are in the prompt, so q09 is complete, but
  q10 and q11 gain a wrong person. The opening passage and 2 others are too few for q16, which finds two of five. On q31,
  which has no answer, it states that no one reported to the candidate.
- **`verdict` fixes comparisons, not retrieval (verified).** On q18 all three answer-first configurations quote both budgets
  and call the smaller one larger; every verdict-first one is right. On q19 the baseline names the wrong person as first,
  though `hybrid` and `per_resume`, also answer-first, are right. `verdict` has the baseline's prompt and passages, so the
  order matters. Lists barely improve, because the missing people are not in the prompt.
- **`read_all` has all evidence and still misjudges (verified).** Every source page is in the prompt, but it fails q21 and
  q31 and misses one of 12 people on q09. On q31 it gives "a team of 11 engineers" as the number of direct reports.
- **`all_pages` (verified)** also fails q22 and q23 and adds a wrong person on q12, for 9% more input tokens. Reading more
  did not help.
- **`shipped` fixes the baseline's failures except q21 and q22.** For q12 only the 4 expected pages are sent (verified).
  q24 and q31 name one person, so only that resume is read (verified). q31 is the one question it gets right and `read_all`
  does not; that less text is the reason is a hypothesis. On q22 the prompt holds only the two expected candidates, and the
  model still names one. On q21 every configuration answers Maren Holloway, though both expected source pages are in the prompt for `per_resume`,
  `shipped`, `read_all` and `all_pages`. 21 of the 32 questions name a person and take one call; 11 take two. q21 (no usable filter) reads
  passages of all 25.

## Limits

- The dev half of these questions was used to choose shipped, and the errors of the test half had been read before. The clean
  comparison is on the 20 holdout questions (`qa_new` in `metrics.json`):

| Holdout | Wrong | List F1 | Correct refusal | Citation P / R | USD per question |
|---|---|---|---|---|---|
| `read_all` | h02, h04, h11 | 0.83 | 1.00 | 0.88 / 0.76 | 0.0072 |
| `shipped` | h04, h07, h08 | 0.94 | 1.00 | 0.88 / 0.83 | 0.0030 |

- Both get 3 of 20 wrong, so there is no evidence that the answers are better. `shipped` has the better lists (a small
  sample), the higher citation recall and the lower cost.
- This is the second holdout run: the answers to h11-h13 changed with the job description, so it is not a first-time test.
- On q22 and similar questions the score only looks for the expected names, so wrong additions are not penalised.
- 21 of 32 questions name a person. A question set with fewer names costs more per question, as the holdout shows.
- Every configuration except shipped was run once with these transcriptions.

## Decision

The default changed from `read_all` to `shipped` on 2026-12-30, on the first holdout run, before the job description
changed. The rule, set before that run, was to keep the new round only if on the holdout extraction is better and question
answering is not worse. Then `shipped` answered more questions correctly and cited worse. The decision was not remade after
the re-run. On today's numbers `read_all` is more accurate on the main 32 (0.94 against 0.88); on the holdout both get 3
wrong, and `shipped` has better lists and costs less. The sum of outcomes on dev (of 16) is 15.0 for `shipped`, 14.0 for
`read_all`, 13.5 for `hybrid`, 13.1 for `verdict`, 13.0 for `all_pages`, 12.8 for `per_resume` and 12.1 for `baseline`.
