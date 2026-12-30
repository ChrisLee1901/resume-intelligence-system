# Task 2 experiments

Model `gemini-3.5-flash-lite`, 32 questions (16 dev, 16 test): 8 list, 16 other answerable, 8 unanswerable. All scores,
tokens, costs and times are in `metrics.json` under `experiments` and are reproduced by `run.py eval`.

## Weakest point of the baseline

Baseline: BM25 ranking, the 10 best passages of all resumes (plus every passage of a candidate named in the
question), answer written before the verdicts. Written before any other experiment configuration was run; `shipped` had
already been scored in Phase 4. These numbers need no model answer: they come from the ranking and the passage
selection over the 24 answerable questions.

List questions are where retrieval fails:

| Questions | Source pages among the passages sent, all / dev / test |
|---|---|
| 8 list questions | 0.57 / 0.59 / 0.54 |
| 16 other answerable questions | 0.96 / 0.92 / 1.00 |

Recall@5 on the BM25 ranking is 0.45 for list questions (dev 0.44, test 0.46) and 0.83 for the others (dev 0.67,
test 1.00). No ranking can give more than 0.88 on list questions, because some have more than 5 source pages
(`retrieval_facts` in `metrics.json`). The worst list question, q12, gets 0 of its 4 source pages; q09 gets 6 of 16.
A top 10 over all resumes cannot hold a list that spans more pages than it has room for, and it gives no passage to a
resume that ranks low.

The baseline's answers, scored afterwards, agree over all questions: list F1 0.65, accuracy on the other answerable
questions 0.81. On dev alone the two are equal (0.75 and 0.75); the gap comes from the test half (0.54 and 0.88).

## Before and after

`hybrid`, `per_resume` and `verdict` each change one thing in `baseline`: the ranking (BM25 plus embeddings), the
selection (from every resume its opening passage and its 2 best others, instead of the 10 best overall), and the reply order (a verdict per resume before the
answer; same prompt). `shipped` is what `ask` does: hybrid ranking, up to 8 passages per resume, verdicts first.
`all_pages` is shipped without a retrieval filter, for reference. `shipped_run1` is shipped asked a second time.

Scores are "all / dev". Tokens and USD are for all 32 questions; seconds are per question.

| Config | List F1 | QA accuracy | Correct refusal | False refusal | Recall@5, not list | Recall@5, list | Context recall | Tokens in / out | USD | Mean s |
|---|---|---|---|---|---|---|---|---|---|---|
| `baseline` | 0.65 / 0.75 | 0.81 / 0.75 | 1.00 / 1.00 | 0.00 / 0.00 | 0.83 / 0.67 | 0.45 / 0.44 | 0.83 / 0.81 | 89,234 / 8,788 | 0.049 | 2.7 |
| `hybrid` | 0.84 / 0.87 | 0.81 / 0.75 | 0.88 / 0.75 | 0.00 / 0.00 | 0.86 / 0.73 | 0.63 / 0.62 | 0.91 / 0.90 | 76,981 / 8,962 | 0.045 | 3.3 |
| `per_resume` | 0.77 / 0.92 | 0.81 / 0.75 | 0.75 / 0.50 | 0.04 / 0.08 | 0.83 / 0.67 | 0.45 / 0.44 | 0.99 / 0.99 | 365,209 / 16,349 | 0.150 | 4.3 |
| `verdict` | 0.58 / 0.75 | 0.94 / 0.88 | 0.88 / 1.00 | 0.04 / 0.00 | 0.83 / 0.67 | 0.45 / 0.44 | 0.83 / 0.81 | 89,234 / 9,004 | 0.049 | 3.1 |
| `shipped` | 0.96 / 1.00 | 0.94 / 0.88 | 0.88 / 0.75 | 0.00 / 0.00 | 0.86 / 0.73 | 0.63 / 0.62 | 1.00 / 1.00 | 583,551 / 17,092 | 0.218 | 2.5 |
| `all_pages` | 0.96 / 1.00 | 0.94 / 0.88 | 1.00 / 1.00 | 0.00 / 0.00 | 0.86 / 0.73 | 0.63 / 0.62 | 1.00 / 1.00 | 632,314 / 13,823 | 0.224 | 4.6 |
| `shipped_run1` | 1.00 / 1.00 | 0.94 / 0.88 | 0.88 / 0.75 | 0.00 / 0.00 | 0.86 / 0.73 | 0.63 / 0.62 | 1.00 / 1.00 | 601,909 / 16,213 | 0.221 | 4.4 |

One question moves list F1 by up to 0.13 on all and 0.25 on dev, accuracy by 0.06 and 0.13, and refusal by 0.13 and
0.25. USD covers the answer requests at the paid price, not embeddings (205 texts, 0.005 USD in total, estimated).
The seven rows together are 225 calls and 0.96 USD, of which `shipped` alone is 32 calls and 0.22 USD. Two calls are
shared by two configurations and counted in both, so 223 were made.

What `run.py eval` costs with nothing recorded (`--live`), extraction included and embeddings not:

| | Generate calls | USD |
|---|---|---|
| Task 1 only: 35 extractions (10 of them p26 to p35, outside the corpus) and `shipped` | 67 | 0.36 |
| With all experiments, as `eval` runs | 258 | 1.10 |

`eval` asks `shipped` first. If another configuration then fails with an API error, it warns and writes the Task 1
scores without the `experiments` section. Replaying the recordings makes no calls and costs nothing.

Do not rank the configurations by latency: the same shipped requests took 2.5 s and 4.4 s on average in two runs.

## Questions whose result changed against the baseline

List questions show F1, the others 1 (right) or 0 (wrong). Dev ids are q09, q11, q13, q15, q19, q25, q29 and q31; test
ids are q10, q12, q16, q18 and q26.

| Config | Better | Worse |
|---|---|---|
| `hybrid` | q10 0.67 → 1, q11 0.67 → 1, q12 0 → 0.22, q15 0.67 → 1, q16 0.50 → 1 | q13 1 → 0.80, q25 1 → 0 |
| `per_resume` | q09 0.67 → 1, q10 0.67 → 0.89, q11 0.67 → 0.80, q15 0.67 → 0.89, q16 0.50 → 0.57 | q29 1 → 0, q31 1 → 0 |
| `verdict` | q18 0 → 1, q19 0 → 1 | q16 0.50 → 0, q26 1 → 0 |
| `shipped` | q09, q10, q11, q15, q16 → 1, q12 0 → 0.67, q18 0 → 1, q19 0 → 1 | q31 1 → 0 |
| `all_pages` | the same eight, with the same scores as shipped | none |

`shipped_run1` is the same as `shipped` except q12 (0 → 1). q23 is wrong in every configuration, so it is not in the
table; `per_resume` refuses it, which is its false refusal. The false refusal of `verdict` is q16.

## Why each change helped or did not

Checked by replaying the recorded answers and the passages in each prompt. Explanations not proven by them are marked
as hypotheses.

### `hybrid`: helps list questions, the limit of 10 passages stays

- **Helped (verified):** q10, q11, q15 and q16 are now complete because passages the baseline left out are in the
  prompt. On q11 the baseline did not send the Vietnamese skills section that lists SAP. On q16 it sent passages of
  three of the five people, but none that names an AWS certification; hybrid sent all five.
- **Did not help (verified):** q09 has 12 matching people and stays at 0.67. Hybrid brings in two of them and pushes out
  two others. On q13 it pushes out the passage of one of three people. A fixed top 10 cannot cover a longer list.
- **q25 (verified):** the text says that the phone number is not listed, but the reply is marked as answered. The same
  contradiction as q31 in `docs/errors.md`. Hypothesis: chance, not the ranking; the person's resume is in both prompts.

### `per_resume`: finds more people, adds wrong ones

- **Helped (verified):** all 25 resumes are in the prompt, so q09 finds all 12 people. No expected person is missing on
  q10, q11 and q15 either.
- **Cost of the wider prompt (verified):** each of those three gets one wrong person. On q11 the quote is about MISA, not
  SAP; on q15 it is "Igbo: Conversational", for Spanish; on q10 the answer names someone its own verdicts do not match.
- **The opening passage and 2 others are too few (verified):** on q16 the certification passages of three of the five people are missing.
  Context recall does not show this, because it counts pages, not passages.
- **Refusals got worse (verified):** q29 answers "650 điểm TOEIC" (a TOEIC score of 650) from the line "IELTS 6.5"; q31
  turns "a team of 11 engineers" into eleven direct reports. Hypothesis: answering first, over many resumes, leaves
  the model no step in which to notice that the fact is missing.

### `verdict`: fixes comparisons, cannot fix retrieval

- **Helped (verified):** on q18 and q19 the baseline quotes the right numbers and dates, then draws the wrong conclusion
  ("larger yearly budget of about $800,000", against $1.8 million). Verdicts first gives the right one from the same
  passages. All three answer-first configurations fail both questions, and all four verdict-first runs pass both.
  This is the most consistent effect here, but it rests on two questions.
- **Lists did not improve:** the passages are the same as the baseline's, so the missing people stay missing. The fall in
  list F1 is q16 alone, and is partly an artefact (verified): both runs say that nobody holds an AWS certification. The
  baseline also marks all seven resumes as matching, so code lists them and three happen to be right; `verdict` refuses.
- **q26 got worse (verified):** asked about Adrian Velmore, it answers with the certificate of Adriana Velmore.
  Hypothesis: a matching verdict written first pulls the "answerable" flag to true.

### `shipped`: best list answers, at the highest cost of the retrieval configurations

- **Helped (verified):** every source page of every question is in the prompt, and the five incomplete lists above
  become complete. q18 and q19 are right, as in `verdict`.
- **q12** went from 0 to 0.67. The baseline names six people whose phone numbers were not in its prompt (verified);
  it probably took "not shown" for "not given" (hypothesis). In shipped the numbers of the four people named wrongly
  are in the prompt.
- **q31 got worse:** the text says that the fact is not stated, the flag says answered. The three questions
  that still fail (q12, q23, q31) are the model's errors, not retrieval's (`docs/errors.md`).
- **Cost:** 6.5 times the baseline's input tokens and 4.5 times its cost, 0.0068 USD per question.
- **Attribution is not possible.** Shipped sends 150 to 156 of the 173 passages on answerable questions, so its context
  recall of 1.00 comes mostly from sending nearly everything, not from ranking well. It is also not the sum of the
  single changes: `per_resume` sends the opening passage and 2 others per resume, shipped up to 8.
- **No evidence that retrieval helps at this size.** `all_pages` has the same list F1 and accuracy, gets q31 right as
  well, and costs 3% more. What the filter saves here is 8% of the input tokens.

### What the scores do not show

On job-description questions the score only looks for the expected names or words, so wrong additions are not
penalised. Some answers scored as correct are partly wrong: on q22 `hybrid` adds five people who do not meet every
requirement, and on q24 `verdict` also denies Docker, AWS and a web framework, which the resume states. `all_pages` makes a similar error on
q24. The answers of `shipped` to these two questions do not have this error.

## Variation between runs

`shipped_run1` differs from `shipped` on one of 32 questions: q12, F1 0.67 → 1, which alone moves list F1 from 0.96 to
1.00. The first run lists four people who do have a phone number, the second does not. q23 and q31 fail in both.
There are only two runs, of one configuration, so the real spread is not known, and a difference of one question
between two configurations is not evidence. The other configurations were run once.

## Decision: the default stays `shipped`

The rule, set before the runs, is to change the default if another retrieval configuration is better than shipped on
dev. It named no metric. The sum of outcomes below and the tie-break after it were chosen after seeing the results, so
this is a judgement, not a test passed. By that sum none is better:

| Dev | List F1 (4 questions) | Accuracy (8) | Correct refusal (4) | Sum of outcomes (of 16) |
|---|---|---|---|---|
| `baseline` | 0.75 | 0.75 | 1.00 | 13.0 |
| `hybrid` | 0.87 | 0.75 | 0.75 | 12.5 |
| `per_resume` | 0.92 | 0.75 | 0.50 | 11.7 |
| `verdict` | 0.75 | 0.88 | 1.00 | 14.0 |
| `shipped` | 1.00 | 0.88 | 0.75 | 14.0 |
| `all_pages` (reference) | 1.00 | 0.88 | 1.00 | 15.0 |

- `verdict` ties with shipped on the sum: it refuses one more question correctly (q31) and has less complete lists. A
  strict reading of refusal alone would favour `baseline` or `verdict`; one question is not enough for that.
- The tie is decided by the weakest point. Lists are where the baseline's retrieval fails, on dev too, and `verdict`
  keeps the top 10 that causes it. The price is 4.4 times the cost of `verdict`.
- `all_pages` is better on dev by one question. It is a reference only: the assignment requires retrieval, and its prompt
  grows with every resume added.

Limits of this decision:

- Four dev questions per group of lists or refusals are very few.
- The prompt and k=8 were tuned on these dev questions with shipped's settings (`docs/tuning.md`), which favours shipped.
- Not tested: hybrid ranking and verdicts first with a small global selection. The single results suggest that it could
  get most of the gain at about a fifth of the cost (hypothesis). Long lists such as q09 would stay incomplete.
