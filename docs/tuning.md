# Tuning log of version 1.1 (dev split only)

The second round, after version 1.1, is in `docs/improvement-log.md`. The scores below are not those of the current version.

Model `gemini-3.5-flash-lite`. No test resume or test question was looked at. Scores come from `ris/metrics.py`
(phase 4 branch, run on this branch's outputs). With 8 dev resumes and 16 dev questions, one item moves a score a lot,
and the questions were used for tuning, so these are not estimates for unseen data.

## Extraction: 8 dev resumes, 316 label values

| Round | Change | Strict micro P / R / F1 | Strict macro F1 | Relaxed micro F1 |
|---|---|---|---|---|
| 0 | first prompt | 0.948 / 0.930 / 0.939 | 0.926 | 0.987 |
| 1 | labelling rules added to the prompt: no location in company or school names; degree keeps the printed separator; a description excludes technology and date lines; skills continue across columns and pages | 0.984 / 0.984 / 0.984 | 0.977 | 0.997 |

Round 0 errors: technology lines at the start of project descriptions, skills lost where the section continued on the
next page, a city appended to names. Remaining after round 1 (5 strict misses): a dropped separator in two degrees, a
city still appended to one school, one wrong end year and one dropped word on a resume. Stopped after one round.

## Question answering: 16 dev questions (8 single/compare/jd, 4 list, 4 unanswerable)

| Round | Change | Answer acc. | List P / R / F1 | Citation P / R | Correct / false refusal |
|---|---|---|---|---|---|
| 0 | first prompt, k=3 | 0.875 | 1.000 / 1.000 / 1.000 | 1.000 / 0.958 | 0.75 / 0.00 |
| 1 | k=8; "answerable" requires the asked fact itself, related information does not count | 0.875 | 0.950 / 0.979 / 0.961 | 1.000 / 0.951 | 1.00 / 0.00 |
| 2 | prompt line: judge every resume against every criterion | 0.875 | 0.950 / 0.979 / 0.961 | 0.917 / 0.910 | 1.00 / 0.00 |
| 3 | round 2 line removed; code drops a list match whose quotes are all from other resumes | 0.875 | 1.000 / 0.979 / 0.989 | 1.000 / 0.951 | 1.00 / 0.00 |

- Requests: rounds 0 to 2 used 78 generate requests for 3 x 16 questions. For most single, compare and
  unanswerable questions the model returned only the verdicts that mattered, so the "missing verdict" retry doubled
  them. The retry now runs only for lists, or when an answer claims to be found with no matching resume. Replaying
  the 16 dev questions then takes 16 requests (all from cache) with the same scores as round 3.
- k: all chunks of the 25 resumes are about 17,000 estimated tokens. k=3 sent about half of that or less, k=8 about
  15,000, under the 60,000 budget that lowers k automatically.
- Round 0: one unanswerable question was answered "true" with a text saying the fact is not stated.
- Round 1: one list answer lost one candidate, and one gained a candidate on a quote copied from another resume.
- Round 2 was reverted: no gain.
- Language of the answer matched the question in every round (English and Vietnamese).

### Still wrong after round 3

- One job-description question with several criteria names one of its two candidates. The other resume is fully in the
  context; the model judges it as not matching.
- One "mentions anywhere" list misses one candidate of twelve.
- List answers cite one page per candidate even when the evidence is also on a second page.

## After code review (live re-run)

Changes: a location is dropped from a company or school name only if it is not part of the official name; calculating
from stated dates or numbers and comparing on stated facts is allowed; a person named in the question without a
verdict triggers the retry; the context budget is also capped at 3/4 of `RIS_TPM`; `index` still writes a BM25-only
index when embedding fails.

| Run | Strict micro F1 | Strict macro F1 | Relaxed micro F1 |
|---|---|---|---|
| after review | 0.984 | 0.983 | 0.997 |

| Run | Answer acc. | List P / R / F1 | Citation P / R | Correct / false refusal |
|---|---|---|---|---|
| after review | 0.875 | 1.000 / 1.000 / 1.000 | 1.000 / 0.958 | 0.75 / 0.00 |

- One unanswerable question is answered "true" again, with a text saying the fact is not stated (round 0's error).
- The job-description question with two expected candidates still names only one (now the other one).
- Extraction still has 5 strict misses, not all the same: a school name is now misread on one scanned resume.
- One resume failed the first `extract` run after five HTTP 503 replies; `index` and a second run extracted it.
- These replace the round 3 numbers; model output varies between runs, so differences of one item mean little.

**Disclosure:** the degree example in the extraction prompt was a label value of a test resume (p11), carried over from
`labels/LABEL_GUIDE.md`. It was replaced with a dev value in both places before this re-run and before the final
evaluation. A second example in the guide was a label value of another test resume (p24). It was never in the prompt and
was replaced only after the final evaluation.

## Index without a prior `extract`

After deleting `.ris/index` and `.ris/extracted`, `python run.py index --input data/resumes` indexed 25 of 25. The API
response cache (`.ris/cache`) was kept, so this checks the code path, not a cold run against the API.
