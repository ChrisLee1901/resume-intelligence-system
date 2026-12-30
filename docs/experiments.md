# Task 2 experiments

Model `gemini-3.5-flash-lite`, 32 questions (16 dev, 16 test): 8 list, 16 other answerable, 8 unanswerable. All scores,
tokens, costs and times are in `metrics.json` under `experiments` and are reproduced by `run.py eval`.

The experiments were first run for version 1.1 and run again after the second round of changes (`docs/improvement-log.md`),
because the new transcriptions change every prompt. The numbers here are those of the new run. The first run is in
this file at tag `v1.1`; where the two disagree, this is said below.

## Weakest point of the baseline

Baseline: BM25 ranking, the 10 best passages of all resumes (plus every passage of a candidate named in the
question), answer written before the verdicts. These numbers need no model answer: they come from the ranking and the
passage selection over the 24 answerable questions. List questions are where retrieval fails:

| Questions | Source pages among the passages sent, all / dev / test |
|---|---|
| 8 list questions | 0.61 / 0.64 / 0.58 |
| 16 other answerable questions | 0.96 / 0.92 / 1.00 |

Recall@5 on the BM25 ranking is 0.50 for list questions (dev 0.50, test 0.49) and 0.81 for the others (dev 0.67,
test 0.96). No ranking can give more than 0.88 on list questions, because some have more than 5 source pages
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
| `baseline` | 0.62 / 0.78 | 0.69 / 0.75 | 1.00 / 1.00 | 0.08 / 0.00 | 0.81 / 0.67 | 0.50 / 0.50 | 0.84 / 0.82 | 77,924 / 8,873 | 32 | 0.046 | 3.2 |
| `hybrid` | 0.83 / 0.87 | 0.75 / 0.75 | 1.00 / 1.00 | 0.00 / 0.00 | 0.86 / 0.73 | 0.63 / 0.62 | 0.91 / 0.90 | 70,971 / 8,376 | 32 | 0.042 | 3.2 |
| `per_resume` | 0.78 / 0.95 | 0.75 / 0.75 | 0.75 / 0.50 | 0.04 / 0.08 | 0.81 / 0.67 | 0.50 / 0.50 | 0.99 / 0.99 | 324,796 / 18,598 | 32 | 0.144 | 3.6 |
| `verdict` | 0.62 / 0.78 | 0.81 / 0.88 | 0.88 / 1.00 | 0.04 / 0.00 | 0.81 / 0.67 | 0.50 / 0.50 | 0.84 / 0.82 | 79,898 / 8,229 | 33 | 0.045 | 4.2 |
| `shipped` | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.00 / 0.00 | 0.86 / 0.73 | 0.63 / 0.62 | 1.00 / 1.00 | 106,338 / 8,191 | 43 | 0.052 | 3.7 |
| `read_all` | 0.99 / 0.99 | 0.81 / 0.88 | 0.88 / 0.75 | 0.00 / 0.00 | 0.86 / 0.73 | 0.63 / 0.62 | 1.00 / 1.00 | 586,555 / 14,882 | 32 | 0.213 | 3.9 |
| `all_pages` | 0.97 / 0.96 | 0.81 / 0.88 | 0.88 / 0.75 | 0.00 / 0.00 | 0.86 / 0.73 | 0.63 / 0.62 | 1.00 / 1.00 | 645,690 / 15,768 | 32 | 0.233 | 6.5 |
| `shipped_run1` | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.00 / 0.00 | 0.86 / 0.73 | 0.63 / 0.62 | 1.00 / 1.00 | 107,311 / 8,054 | 43 | 0.052 | 5.7 |

One question moves list F1 by up to 0.13 on all and 0.25 on dev, accuracy by 0.06 and 0.13, and refusal by 0.13 and
0.25. USD covers the answer requests at the paid price, not embeddings.

Do not rank the configurations by latency: the same shipped requests took 3.7 s and 5.7 s on average in two runs.

What `run.py eval` costs with nothing recorded (`--live`), embeddings not included: 441 generate calls for USD 1.52. Of
these, 78 calls and USD 0.21 are the system's own scores (35 extractions, 43 calls for the 32 questions). The rest are the
experiments, the extraction by the version 1.1 prompt, and the 40 later questions under two methods.

## Questions whose result changed against the baseline

List questions show F1, the others 1 (right) or 0 (wrong). The baseline is also wrong on q09, q12 and q16 (lists), q18, q19,
q22, q23 and q24.

| Config | Better | Worse |
|---|---|---|
| `hybrid` | q09 0.59 → 0.67, q10 0.86 → 1, q11 0.67 → 1, q12 0 → 0.18, q15 0.86 → 1, q16 0 → 1, q18 0 → 1 | q13 1 → 0.80 |
| `per_resume` | q09 0.59 → 1, q10 0.86 → 0.89, q11 0.67 → 0.80, q15 0.86 → 1, q16 0 → 0.57, q24 0 → 1 | q29 1 → 0, q31 1 → 0 |
| `verdict` | q18 0 → 1, q19 0 → 1 | q26 1 → 0 |
| `read_all` | q09 0.59 → 0.96, q10, q11, q12, q15, q16 → 1, q18 0 → 1, q19 0 → 1 | q31 1 → 0 |
| `all_pages` | q09 0.59 → 0.96, q10, q11, q16 → 1, q12 0 → 0.89, q15 0.86 → 0.89, q18 0 → 1, q19 0 → 1 | q31 1 → 0 |
| `shipped` | q09, q10, q11, q12, q15, q16 → 1; q18, q19, q22, q23, q24 0 → 1 | none |

`shipped_run1` has the same outcome as `shipped` on every question. Only citations differ: on q12 it cites nothing.

## Why each change helped or did not

Checked by replaying the recorded answers and the passages in each prompt. Explanations not proven by them are marked
as hypotheses.

- **`hybrid` helps lists; the limit of 10 passages stays (verified).** q10, q11, q15 and q16 become complete because passages
  the baseline left out reach the prompt. q09 has 12 matching people and finds 6. On q13 the passage of one of three
  people is pushed out.
- **`per_resume` finds more people and adds wrong ones (verified).** All resumes are in the prompt, so q09 is complete, but
  q10 and q11 gain wrong people. The opening passage and 2 others are too few for q16, which finds two of five. On q29 an
  IELTS score of 650 is made up; on q31 "a team of 11 engineers" is given as the number of direct reports.
- **`verdict` fixes comparisons, not retrieval (verified).** On q19 every answer-first configuration quotes both dates and
  names the wrong person as first; every verdict-first one is right. On q18 two of three answer-first ones fail. In the
  first run all three did. It is the same prompt and the same passages, so the order matters. Lists do not improve, because the
  missing people are not in the prompt. On q26 it answers with the certificate of Adriana Velmore for Adrian Velmore.
- **`read_all` has all evidence and still misjudges (verified).** Every source page is in the prompt, but it fails q22, q23, q24
  and q31 and misses one of 12 people on q09. In version 1.1 the same method got q22 and q24 right and failed q12,
  q23 and q31. The method and the prompt are the same, but the page transcriptions and the passages (173 then, 204 now) are not. So
  these judgements are unstable, and part of the gap to shipped comes from q22 and q24, which v1.1 did not fail.
- **`all_pages` (verified)** fails the same four questions as `read_all` and adds a wrong person on q12 and q15, for 9% more. Reading more
  did not help.
- **`shipped` fixes all of them.** For q12, q22 and q23 the conditions leave exactly the expected people (verified). q24 and
  q31 name one person, so only that resume is read (verified). That less text in the prompt is what makes these two right is a hypothesis.
  21 of the 32 questions name a person and take one call; 11 take two. q21 (no usable filter) reads passages of all 25.

## Limits

- The dev half of these questions was used to choose shipped, and the errors of the test half had been read before. The clean
  comparison is on the 20 holdout questions (`qa_new` in `metrics.json`):

| Holdout, one run | Wrong | List F1 | Correct refusal | Citation P / R | USD per question |
|---|---|---|---|---|---|
| `read_all` | h02, h07, h19 | 0.83 | 0.75 | 0.88 / 0.85 | 0.0071 |
| `shipped` | h07 | 0.97 | 1.00 | 0.81 / 0.79 | 0.0028 |

- 3 wrong against 1 of 20 is not strong evidence that the answers are better. The lower cost is certain; the citations are worse.
- On q22 and similar questions the score only looks for the expected names, so wrong additions are not penalised.
- 21 of 32 questions name a person. A question set with fewer names costs more per question, as the holdout shows.
- Every configuration except shipped was run once with these transcriptions.

## Decision

The default changes from `read_all` to `shipped`. The rule, set before the holdout run, was to keep the new round only if on
the holdout extraction is better and question answering is not worse. Answers were better and cheaper, citations were worse. We read "not
worse" as the answers, which is a judgement. The sum of outcomes on dev (of 16) is 16.0 for shipped, 14.1 for `verdict`,
14.0 for `read_all`, 13.8 for `all_pages`, 13.5 for `hybrid`, 13.1 for `baseline` and 11.8 for `per_resume`.
