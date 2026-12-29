# Task 2 experiments

Status: not finished. The daily Gemini quota ran out during the baseline, so there are no QA results for any
experiment yet and `metrics.json` has no `experiments` section.

## Weakest point of the baseline

Baseline: BM25 ranking, the 10 best passages of all resumes (plus every passage of a candidate named in the
question), answer written before the verdicts. Written before any other configuration was run. These numbers need no
model answer: they come from the ranking and the passage selection over the 24 answerable questions.

List questions are where retrieval fails:

| Questions | Source pages among the passages sent, all / dev / test |
|---|---|
| 8 list questions | 0.57 / 0.59 / 0.54 |
| 16 other answerable questions | 0.96 / 0.92 / 1.00 |

Recall@5 on the BM25 ranking is 0.45 for list questions (dev 0.44, test 0.46) and 0.83 for the others (dev 0.67,
test 1.00). No ranking can give more than 0.88 on list questions, because some have more than 5 source pages
(`retrieval_facts` in `metrics.json`). The worst list question, q12, gets 0 of its 4 source pages; q09 gets 6 of 16. A top 10 over all resumes
cannot hold a list that spans more pages than it has room for, and it gives no passage to a resume that ranks low.

The baseline's answer scores are not reported: 21 of its 32 questions were answered before the quota ran out.

## Reading the shipped result

- Shipped (up to 8 passages per resume) sends 150 to 156 of the 173 passages on answerable questions. Its context
  recall of 1.00 comes mostly from sending nearly everything, not from ranking well.
- So if shipped ties with `all_pages`, that is no evidence that retrieval (RAG) helps or does not hurt at this size.
- Shipped is not the sum of the single changes: `per_resume` sends 3 passages per resume (opening passage and 2
  best others), shipped sends 8. The effect of shipped cannot be attributed to the three changes measured alone.
