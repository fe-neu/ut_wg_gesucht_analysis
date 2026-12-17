# AGENTS.md

Instructions for coding agents (Claude Code, Copilot, Codex, ...) working in this repository.
Team members are expected to follow the same rules.

This is a Data Literacy 2026/27 project (Group 28): an analysis of room prices in shared flats
in Tübingen, based on WG-Gesucht listings that our own scraper collects (repo `fe-neu/ut_wg_scraper`).
The research questions and the planned approach are in [prereg.md](prereg.md). Read it before you
start any analysis.

The core rule: **every number in the report must be traceable** to a figure or table, to the script
that made it at one commit, to one version of the data, and to the source. An agent writes code
in a minute, but it does not keep that chain. The repository has to.

---

## 1. The team member is the pilot

We are responsible for every result in the report, and we have to explain and defend each one
in the oral defence. So the agent assists; the team member decides.

- **No analysis without a go.** Only start analysis work (anything that computes a result about
  the data, fits a model, makes a figure for the report, or chooses which data to use) when it has
  been discussed and the team member has explicitly asked for it.
- **Plan first, then code.** Before analysis work, say in plain words what you are going to do:
  the question, the data, the method, and the choices involved. Wait for the go.
- **Weighty decisions are the team member's.** For any decision listed below, present the options
  with their trade-offs and a recommendation, then wait. Do not pick one silently, and do not
  pick one "for now" to keep going.
  - excluding or filtering rows, handling outliers
  - handling missing values (dropping, imputing, recoding)
  - recoding, merging or translating categories
  - feature selection and encoding, model choice, train/test splits, metrics
  - anything that departs from prereg.md
  - changing a schema, a test, `DATA_REF`, or adding a dependency
  - deleting files or data
- **Stop when you hit an unplanned decision.** If such a choice comes up in the middle of a task,
  stop at that point and ask, instead of finishing the task on an assumption.
- **The team member must understand what was done.** Keep changes small enough to review. Explain
  what the code does and why, in terms of the data, not only the code. If the team member seems
  unsure about a method, explain it before using it, not after.
- **Mechanical work needs no separate go** once asked for: formatting, lint fixes, docstrings,
  renaming, and refactors that do not change any output (check that they don't).
- **Report what you checked**, not just that "it ran" or "tests pass".

## 2. Project layout

```
README.md            what, who, how to rerun it
AGENTS.md            this file
prereg.md            preregistration: committed before the analysis, do not edit (see 6.)
analysis_log.md      lab book: tried, failed, checked, what the AI got wrong   (to be created)
pyproject.toml       dependencies; uv.lock pins them. Commit both together.
.env.example         template for .env (GITHUB_TOKEN). .env itself is never committed.
data/raw/            downloaded scraper CSVs: private, git-ignored, read-only
  *.example.csv      synthetic rows in the exact scraper format: tracked, safe to share
data/processed/      made by code, can be deleted at any time                  (planned)
src/wg_analysis/     reusable functions: config, load, clean, model
  config.py          paths, scraper repo URL, DATA_REF (commit/branch of the data)
  data/load_data.py  load_listings_df, load_seen_df, load_seen_frequent_df
  data/schemas.py    pandera schemas: what must hold for the raw data
exp/                 one script per question, e.g. exp_FN_001_price_vs_sqm.py   (planned)
figs/                one script per figure; make_figures.py builds all of them
report/              report.tex (NeurIPS style), reads report/figures/*.pdf
  references.bib     exported from Zotero: read-only (see 7.)
tests/               pytest tests                                              (planned)
```

- `src/` holds code that is used twice or more. `exp/` and `figs/` import from `wg_analysis`;
  they do not copy-paste loading or cleaning code.
- Experiment scripts are named `exp_<INITIALS>_<NNN>_<topic>.py`, like pages in a lab book.
  Start each one with a short docstring: the question, the link to prereg.md (e.g. "RQ2"),
  the author, the date.
- Never create `final_v2_new.py`-style copies. Change the file; git keeps the history.
- Notebooks are for exploring only. Final code lives in scripts. Before committing a notebook,
  restart the kernel and run all cells.

## 3. Environment and commands

The environment is managed with [uv](https://docs.astral.sh/uv) and pinned in `uv.lock`.

```bash
uv sync                             # create .venv from uv.lock
uv run python figs/make_figures.py  # build all figures into report/figures/
uv run ruff check                   # lint (includes import sorting)
uv run ruff check --fix             # fix what ruff can fix
```

- Add dependencies only with `uv add <pkg>` (or `uv add --dev <pkg>`), after the team member
  agreed, and commit `pyproject.toml` and `uv.lock` together.
- **Do not invent packages.** Before adding or importing a package you have not seen in this
  repo, check that it exists on PyPI under exactly that name and is the well-known project you
  mean. Made-up package names can be registered by attackers ("slopsquatting").
- Fix every random seed (numpy `default_rng(seed)`, scikit-learn `random_state`, train/test
  splits, bootstraps). Put the seed in the script, not in your head.
- A change is only done when it also runs from a fresh clone: `uv sync` plus the documented
  command, without files that only exist on your machine.

## 4. Data

### Where it comes from

- `load_*_df()` downloads `listings.csv`, `seen.csv` and `seen_frequent.csv` from the scraper
  repo through the GitHub API at `DATA_REF` (see `config.py`), using `GITHUB_TOKEN` from `.env`.
- `cache="build"` downloads and stores the file in `data/raw/`; `cache="use"` reads the stored file.
- When a result is final, pin `DATA_REF` to a **commit hash** of the scraper repo, not `main`,
  so the number can be reproduced with the same data later. Note the hash in the analysis log.

### Rules

- **`data/raw/` is read-only.** Never edit, overwrite, filter or "fix" a raw file. Every later
  stage (cleaned data, task data, results) is made by code and can be regenerated.
- **The real data is private.** Never commit it, never paste raw rows into commits, issues, PR
  descriptions, logs or prompts to external services. For examples, tests and debugging output
  use the `*.example.csv` files or synthetic data.
- **Never print, log or commit `GITHUB_TOKEN` or anything else from `.env`.**
- Keep the data life cycle explicit: raw → cleaned → task data → results → claim. Each arrow is
  code, and each arrow is a place where a number can change without anyone noticing.

### What the data is (check this before you trust a result)

- `listings.csv`: one row per listing (`id` is unique). `source` is `main` (twice a day) or
  `frequent` (hourly scraper).
- `seen.csv`: one row per listing ID per main run (`id`, `seen_at`).
- `seen_frequent.csv`: one row per card per hourly run, in page order (`position` is 1-based).
- Costs are EUR. `rent`, `utilities_cost`, `other_costs` are per month; `deposit` and
  `severance_agreement` are one-off.
- `upload_time` is *estimated* from text like "vor 3 Stunden": treat it as approximate.
- `floor`: ground floor (EG/Hochparterre) is 0, basement (UG/Keller/Souterrain) is -1.
- Some columns are raw German labels from the site (`building_type`, `furnished`, `parking`,
  `floor_raw`, `internet_speed_raw`). Do not translate or merge their categories without a
  decision by the team (see 1.).

### Parsing traps

- **Time zones.** Timestamps in the files have mixed UTC offsets (+02:00 / +01:00), because the
  collection period (from 19 Oct 2026) crosses the DST change on 25 Oct 2026. The schemas convert
  them to `Europe/Berlin`. Always derive dates, weekdays and hours from Berlin time, never from
  UTC: midnight in Tübingen is 22:00 or 23:00 of the previous day in UTC, so `utc=True`
  followed by `.dt.date` or `.dt.day_name()` shifts every day by one.
- **Read CSVs with `dtype=str`** and let the pandera schema coerce the types. Without it, pandas
  reads `plz` as a float (72074.0), and casting the text `"False"` to `bool` gives `True`.
- German number formats: in German text `1.234` is 1234 and `78,33` is 78.33. Check what a
  parser does with them before trusting it.

## 5. Testing: test what must hold

Analysis code often has no known right answer. Test properties that must hold instead.

- The pandera schemas in `src/wg_analysis/data/schemas.py` are the first line of tests. All data
  must pass them. **If data fails a schema, stop and report it. Do not loosen the schema to make
  the data pass**; that is a team decision, recorded in the analysis log.
- Write data assertions in the pipeline where they carry knowledge about the data, e.g.:
  ```python
  assert listings.id.is_unique                     # one row per listing
  assert listings.sqm.between(5, 60).all()         # placeholder bounds: agree on them as a team
  n = len(listings)
  listings = listings.merge(other, on="id", how="left")
  assert len(listings) == n                        # a join adds no rows
  ```
- Strongest test: simulate data with a known effect (e.g. rent = a + b·sqm + noise, with a fixed
  seed) and check that the pipeline recovers it.
- Tests go in `tests/` and run with pytest (add it with `uv add --dev pytest` when the first test
  is written).

### Rules for agents writing tests

- A test written from the output checks the output; a test written from the question checks the
  claim. Write tests from what we know about WG-Gesucht and Tübingen, not from what the code
  happened to produce.
- **Never change, weaken, skip or delete an existing test to make it pass.** If a test fails,
  fix the code, or stop and explain why you think the test is wrong.
- Tests that encode domain knowledge are written or approved by a team member. Agent-written
  tests are marked as such in the commit message.

## 6. Analysis: surface the forking paths, the team decides

Many reasonable choices made after seeing the data inflate false positives, without any bad
intent. The agent's job is to make these choices visible, not to make them (see 1.).

- **The preregistration comes first.** Do not edit `prereg.md`. If a proposed step departs from
  it (other model, other features, other exclusions), say so before doing it. Once the team
  member agrees, record the deviation and its reason in `analysis_log.md`, so it can be reported.
- Every choice made after looking at the data (exclusions, outliers, feature encoding, missing
  values, model choice) is a forking path. Propose it, get it confirmed, make it explicit in code,
  and log it. Do not quietly try variants until a result "looks right".
- **Remove no row without a confirmed reason.** When you propose a filter, say how many rows it
  would remove and why. Check whether the removals cluster (one district, one scrape run, one
  date): that is usually a data problem, not an outlier.
- Missing values: propose a handling per variable; do not drop rows with any missing value by
  default.
- Our claims are about **asking prices and associations**, not final rents or causal effects,
  and not about the start or end of the semester (see Scope in prereg.md). Do not write
  conclusions beyond that.
- **Fix the problem, not the error message.** When code fails, find out why before changing it.
  Passing `utc=True`, `errors="coerce"`, `dropna()` or a broad `try/except` makes the error go
  away, and can silently change every number downstream. If the real fix involves a decision
  from the list in 1., ask.
- When asked to confirm a hypothesis, test it; report a null result as a null result.
  When given a metric, do not optimise it at the cost of the question.
- Plot the data before modelling it. Check distributions and outliers against common sense
  (room sizes, rents, flatmate counts), and show the team member what you see.

## 7. Report, figures and references

- Every figure is made by a script in `figs/`, never by hand and never inside the report.
- One figure per file. The figure function has the signature
  `def <name>(out: Path, width: float, aspect: float = ...) -> None`, saves
  `out / f"{Path(__file__).stem}.pdf"`, and is added to `FIGURES` in `figs/make_figures.py`.
  The file name and the PDF name match.
- Use `width` as passed in (NeurIPS text width, 5.5 in) so fonts are readable in print.
- **Every number in the report is printed by a script; nothing is retyped by hand.** If a number
  goes into the text, the script that computes it must print or write it.
- **`report/references.bib` is read-only.** It is generated only by exporting from Zotero. Never
  edit it, add entries to it, or reformat it. If a citation is missing, tell the team member which
  source to add in Zotero. Never invent a reference, a DOI or a citation key: cite only keys that
  already exist in the file.
- Built files (`*.pdf`, LaTeX build files) are git-ignored and stay out of git.

## 8. Git and provenance

- **Do not commit unless a team member asks you to.** The same goes for pushing, branching off,
  merging and tagging. Leave changes in the working tree and say what changed.
- Work on a branch, not on `main`. Small commits, one self-contained change each, ideally working.
- Commit messages use a type prefix (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `exp:`) and
  say **why**: "fix: Parse True/False text explicitly, bool("False") is True", not "fix".
- **Say what an agent wrote, in the message body only.** Name the tool, model and access, as in
  the existing history, e.g.
  `The pandera schemas were written with Claude Code (Claude Opus 5.5, Claude Pro subscription).`
  This feeds `report/sections/ai_tools.tex`.
- **No `Co-authored-by:` trailers** (and no "Generated with ..." footers) in commits or PR
  descriptions: we do not want agents listed as contributors on GitHub. If your tool adds such a
  line by default, remove it.
- Commit the code that produced a result, together with the data version (`DATA_REF`) and the
  environment (`uv.lock`). The prompt is not the method: a chat cannot be rerun, the code can.
- Never commit secrets (`.env`), private data (`data/raw/*` except `*.example.csv`), or build
  artefacts.
- Never rewrite pushed history or force-push. The team tags the submitted state
  (`git tag submission`).

## 9. Analysis log

`analysis_log.md` is the lab book of the analysis (create it with the first entry if it does not
exist yet). Write an entry the day it happens, one per question (not per prompt), and keep the
failures: they are what reviewers, the TA and we ourselves will ask about later.

```
## 2027-01-12  Rent vs. room size, RQ1 (FN)
asked:   Claude Code (Claude Opus 5.5) to fit rent ~ sqm + district
it did:  proposed dropping 41 listings with missing district
checked: 38 of the 41 are from one scrape run on 2026-11-02
wrong:   scraper failed to parse the address that day, not missing data
decided: FN: recover district from raw_address instead of dropping;
         test: no run loses > 5% of rows
         commit abc1234, DATA_REF 9f8e7d6
```

Every weighty decision (see 1.) gets a `decided:` line naming the team member who made it.
When an agent finishes a piece of analysis, it drafts the entry (what was asked, what it did,
what it proposed) and a team member completes "checked", "wrong" and "decided".

## 10. Before you report a task as done

- [ ] The task was asked for, and every weighty decision in it was confirmed by a team member.
- [ ] It runs from a fresh `uv sync`, with fixed seeds, and `uv run ruff check` passes.
- [ ] No raw data, tokens or `.env` content in the diff, the output or the commit message.
- [ ] Row counts before and after each filter or join are known and explained.
- [ ] Dates and weekdays come from Europe/Berlin time.
- [ ] No test, schema or `references.bib` entry was changed without being asked; agent-written
      tests are marked.
- [ ] Deviations from prereg.md and choices made after seeing the data are in the analysis log.
- [ ] Nothing was committed or pushed unless a team member asked.
- [ ] The summary to the team says what was **checked** and what is still **open for decision**.
