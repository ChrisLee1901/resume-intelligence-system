# Resume Intelligence System

Extracts structured data from resumes (text PDF, scanned PDF, JPG/PNG) into JSON and answers questions about the
candidates, citing resume and page. Command-line only. The models run on the Gemini API.

## Setup

Get a Gemini API key from Google AI Studio, then copy the example settings and put the key in `GEMINI_API_KEY`:

```
cp .env.example .env
```

`.env` is read from the project folder; environment variables override it.

With [uv](https://docs.astral.sh/uv/) (Python 3.12):

```
uv sync --frozen --no-dev
```

With Docker:

```
docker build -t resume-intelligence .
```

## The four commands

```
uv run --no-dev run.py extract --input data/resumes --output out/extracted
uv run --no-dev run.py index   --input data/resumes      # or --input out/extracted
uv run --no-dev run.py ask     --questions labels/qa_gold.jsonl --output out/answers.jsonl
uv run --no-dev run.py eval    --labels labels/ --output metrics.json
```

With the virtual environment activated (`source .venv/bin/activate` in bash, `.venv\Scripts\activate` in Windows
PowerShell), `python run.py ...` is the same.

- `extract` writes one `<resume_id>.json` per file, following `resume.schema.json`. The id is the file name without
  its extension (with the extension appended if two files share a name). Subfolders are included.
- `index` takes the folder of resume files, or the output folder of `extract`. It reuses what `extract` already did and
  writes `.ris/index`. For the output folder, keep the `.ris` that `extract` wrote (in Docker, mount the same `.ris` for both).
- `ask` first works out whose resumes a question is about. If it names people, those are the ones. Otherwise a small model
  call turns the question into conditions and code checks them. `ask` reads the matching resumes whole if they fit, or
  passages of every resume if nothing can be narrowed.
- `ask` reads one JSON object per line with `id` and `question`, and writes
  `{"id", "answer", "citations": [{"resume_id", "page", "quote"}], "answerable"}`. It needs `index` first.
  Questions about "the job" or "the role" are judged against `job_description.md`.
  In Docker, to use another one, add `-v "${PWD}/job_description.md:/app/job_description.md:ro"` to `ask`.
- `eval` scores the system on `labels/` and needs no key for the committed dataset (see below). If `labels/extra/`
  exists, extraction is also scored on it, separately and per file type; those resumes are not in the question corpus.
  In this repository it holds 4 simple text PDFs and 6 harder images, all AI-written, AI-labelled and reviewed by
  me; the images follow layouts of 20 real resumes I collected (`REPORT.md`). `labels/holdout/` (6 resumes), `labels/qa_tune.jsonl` and `labels/qa_holdout.jsonl` are scored
  too, with the method of version 1.1 next to the current one; the scored files of these sets were made by AI. I typed the
  10 main-set extraction labels by hand (an AI draft came first) and labelled p36 to p41 by hand in `labels/manual/ie_gold_hand.json` (`labels/PROVENANCE.md`).

`extract`, `index` and `ask` stop with an error if no key is set.

### In Docker

These work as written in PowerShell and in bash (in Git Bash on Windows, run `export MSYS_NO_PATHCONV=1` first).
After the image name, leave out `python run.py` and start with the command (`extract`, `index`, `ask` or `eval`).
`.ris/` must be mounted: it holds the index and the response cache, which are otherwise lost with the container.

```
docker run --rm --env-file .env -v "${PWD}/data/resumes:/app/input:ro" -v "${PWD}/.ris:/app/.ris" -v "${PWD}/out:/app/out" resume-intelligence extract --input input --output out/extracted

docker run --rm --env-file .env -v "${PWD}/data/resumes:/app/input:ro" -v "${PWD}/.ris:/app/.ris" resume-intelligence index --input input

docker run --rm --env-file .env -v "${PWD}/labels/qa_gold.jsonl:/app/questions.jsonl:ro" -v "${PWD}/.ris:/app/.ris" -v "${PWD}/out:/app/out" resume-intelligence ask --questions questions.jsonl --output out/answers.jsonl

docker run --rm -v "${PWD}/.ris:/app/.ris" -v "${PWD}/out:/app/out" resume-intelligence eval --labels labels/ --output out/metrics.json
```

Replace `data/resumes` and `labels/qa_gold.jsonl` with your own folder and file. The key is passed only at run time (`--env-file`, or `-e GEMINI_API_KEY`); `.env` is
not copied into the image. The image does contain `labels/`, `data/`, `recordings/` and `job_description.md` as they
were at build time. On Linux, add `--user "$(id -u):$(id -g)"` and create `.ris/` and `out/` first, so the files
belong to you.

## Settings

| Name | Default | Meaning |
|---|---|---|
| `GEMINI_API_KEY` | none | API key |
| `RIS_MODEL` | `gemini-3.5-flash-lite` | extraction and answering |
| `RIS_FALLBACK_MODEL` | `gemini-3.1-flash-lite` | used by `extract`, `index` and `ask` once the daily quota of `RIS_MODEL` is used up (`eval` stops instead) |
| `RIS_EMBED_MODEL` | `gemini-embedding-2` | embeddings (768 dimensions), combined with BM25 for retrieval |
| `RIS_RPM` | 12 | requests per minute, counted separately for generate and for embedding |
| `RIS_TPM` | 200000 | generate input tokens per minute |
| `RIS_EMBED_TPM` | 25000 | embedding tokens per minute |
| `RIS_MAX_CONTEXT_TOKENS` | 60000 | target size of the resume passages when a question is read from every resume, or from those that pass its conditions |

On a key with a small quota, lower `RIS_TPM`; the passage limit follows. The target size of the passages sent with a
question that is not only about named people is the smaller of `RIS_MAX_CONTEXT_TOKENS` and 3/4 of `RIS_TPM`, reached by taking fewer passages per resume.
It is not a hard limit: at least one passage of every resume is kept, and the resumes of people named in the
question are always read whole. Resumes selected by conditions are read whole as long as they fit.

## Cost

Computed from the token counts in `metrics.json` (`usage`) at the paid standard tier prices recorded there (read on
2026-12-29): `gemini-3.5-flash-lite` USD 0.30 input / 2.50 output per million tokens, `gemini-embedding-2` USD 0.20.

| Step | Measured | USD measured | Basis for 30 resumes | USD for 30 resumes |
|---|---|---|---|---|
| Extraction | 25 resumes: 57,571 in, 36,674 out | 57,571 x 0.30/1M + 36,674 x 2.50/1M = 0.1090 | x 30/25 | 0.131 |
| Embeddings | 276 texts, about 52,026 tokens | 52,026 x 0.20/1M = 0.0104 | x 30/25 (upper bound, includes the questions) | 0.012 |
| 32 questions | 43 calls: 151,770 in, 9,237 out | 151,770 x 0.30/1M + 9,237 x 2.50/1M = 0.0686 | x 30/25, if prompts grow with the number of resumes | 0.082 |

So processing 30 resumes costs about USD 0.14, and each question about them about USD 0.002 (USD 0.23 for 30
resumes and 32 questions). Two thirds of these questions name a person, which is the cheapest case; the 20 holdout questions
cost USD 0.0030 each, and one that reads from every resume about USD 0.007. These are estimates from 25 synthetic resumes; longer resumes cost more, and failed
attempts and embedding token counts are not measured exactly. A question that names nobody takes two calls, and one more
can be sent when verdicts are missing from the reply.

## Free tier

Observed for `gemini-3.5-flash-lite` while building this: 15 requests per minute and 500 requests per day, counted per
Google Cloud project, not per key. Limits can change; check yours in AI Studio.

Use a billed key for real people's resumes. On the free tier Google may use the content you send to improve its
products. The dataset here is synthetic.

## Recorded responses, `--record` and `--live`

`recordings/` holds the model replies for the committed dataset. Any request identical to a recorded one is answered
from there, then from `.ris/cache`, and only otherwise sent to the API. So `eval` reproduces the scores in
`metrics.json` without a key and prints `718 replayed from recorded API responses, 0 live` (442 generate
replies and 276 embeddings). If you change the
resumes, the labels' questions, a prompt or a model, the missing replies need a key. Low values of `RIS_TPM` or
`RIS_MAX_CONTEXT_TOKENS` also change the prompts, so `eval` then needs a key.

- `eval --live` ignores recordings and cache and calls the API again (needs a key; scores can differ, model output
  varies). It makes 442 generate calls for about USD 1.63, plus embeddings (about USD 0.01). Of these, 78 calls and
  USD 0.22 are the system's own scores (35 extractions, 43 calls for 32 questions); the rest are the Task 2 experiments and
  the comparison with version 1.1. At the default 12 requests per minute this takes at least 37 minutes (computed).
- The system's own scores come first. If an experiment then fails with an API error, such as a used-up daily quota,
  `eval` prints a warning and writes `metrics.json` without the `experiments` section. If only the repeated run
  `shipped_run1` fails, only that run is left out. The extra resumes are left out in the same way if the API fails on them.
- `eval --record` copies the replies used into `recordings/`. In Docker, also mount `recordings/` or they are lost.

## Known behaviour

- A file that cannot be processed does not stop the batch. `extract` writes an empty result for it; `index` leaves
  it out but still writes the index for the rest. The error is printed; the exit code is 1 only if no file could be
  processed, or if the daily quota ran out during `extract` (run it again later).
- If the daily quota of both `RIS_MODEL` and `RIS_FALLBACK_MODEL` runs out during `index`, the previous index is left
  unchanged.
- If embedding fails, `index` and `ask` print a warning and use BM25 only; `index` then replaces the previous index with
  a BM25-only one, so run `index` again later. `eval` stops instead.
- `ask` writes an error line for a question that fails and exits with code 1.
- If the model turns a question into a wrong condition, a matching person can be left out without a warning (error 1 in
  `REPORT.md`).

## More

`REPORT.md` (design, results, errors, limitations), `docs/experiments.md` (Task 2), `docs/errors.md` (error analysis),
`docs/tuning.md` (tuning log of version 1.1), `docs/improvement-log.md` (what changed after version 1.1, every run and source), `AI_USAGE.md` (what I did and what AI did), `data/ATTRIBUTION.md` (where the resumes come from),
`labels/PROVENANCE.md` (who labelled what).

Tests: `uv run pytest`.
