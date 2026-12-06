# onto2050-evidence-cards

[![tests](https://github.com/philipp-gandolfi/onto2050-evidence-cards/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/onto2050-evidence-cards/actions/workflows/tests.yml)

**CMAP tracks the ON TO 2050 plan with 38 indicator folders. onto2050-evidence-cards gives each one a card: what it measures, what it cannot show, and what would make it checkable, built by written rules from CMAP's own published facts.**

Independent open-source project. Not affiliated with or endorsed by the Chicago Metropolitan Agency for Planning (CMAP). Indicator titles, summaries, sources and column names come from [CMAP-REPOS/ONTO2050-indicators](https://github.com/CMAP-REPOS/ONTO2050-indicators), licensed CC BY 4.0.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard library at runtime · CMAP indicator facts under CC BY 4.0

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/onto2050-evidence-cards?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `onto2050-evidence-cards demo`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/onto2050-evidence-cards
cd onto2050-evidence-cards
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
onto2050-evidence-cards demo
```

## What you will see

```text
38 ON TO 2050 indicators from https://github.com/CMAP-REPOS/ONTO2050-indicators
(snapshot 2026-09-04, CC BY 4.0, Chicago Metropolitan Agency for Planning)
Kinds: activity 5, condition 3, outcome 21, time 5, value 4
With a target: 31
Showing groups (race, quintile or area type): 10
Sample-survey based, no margins of error in the CSV: 9
Proposed by this repository, not CMAP indicators: 1

### [Chicago Terminal Carload Transit Time](https://www.cmap.illinois.gov/2050/indicators/terminal-carload-transit)

The indicator measures the fluidity of the Chicago Terminal, which is important to the economic strength of the region’s rail industry.

*Kind:* time · *Target:* yes · *Groups shown:* no · *Source:* CMAP analysis of Chicago Transportation Coordination Office data provided by RailInc

**What it cannot show**

- It is one regional figure: it cannot show who gained and who lost.
- An annual average hides the worst days and the people who wait longest.
- A change in the series does not show which policy or investment caused it.

**What would make it checkable**

- Add the same measure across income groups or places.
- Add a high percentile (for example the 95th) next to the average.
- State the review date and what happens if the series misses the target.

### PROPOSAL, not a CMAP indicator: [Truck travel time reliability on the region's Interstates](https://www.law.cornell.edu/cfr/text/23/490.611)

Shippers plan around a bad day, not an average one. For each Interstate segment and time period, the ratio of the 95th to the 50th percentile truck travel time (TTTR), as defined in 23 CFR 490.607 and 490.611, reported by corridor next to the existing Chicago Terminal carload transit time.

*Kind:* time · *Target:* no · *Groups shown:* no · *Source:* Proposed: FHWA National Performance Management Research Data Set (NPMRDS) truck travel times, the data set CMAP already uses for two highway indicators

**What it cannot show**

- It measures trucks on Interstates only, not local roads, rail or the last mile.
- It shows how unreliable travel is, not what the delay costs shippers or why it happened.
- A regional index hides the corridors where most freight moves.

**What would make it checkable**

...
```

## The problem

An indicator dashboard answers "is the line going up?" A reader also needs to know what a line cannot tell: whether a survey change is noise, whether a regional average hides losers, whether a count of things built says anything about service, and whether a gross value stays in the region.

## What it does

The tool reads each indicator's readme (title, summary, source, column names) and applies rules from `cards.py`:

- survey source and no margin-of-error column → the change may be sampling noise
- one regional figure for an outcome → it cannot show who gained and who lost
- a count of things done or built → pair it with a result for the people served
- asset condition → not service reliability or lifecycle cost
- an annual average of time or delay → add a high percentile
- a gross value (exports, market value) → not value added or wages; for exports, the exporter's address is not the place of production
- every card: a change in the series does not show what caused it

One more card is a **proposal, not a CMAP indicator**: truck travel time reliability on the region's Interstates, the ratio of the 95th to the 50th percentile truck travel time as defined in 23 CFR 490.607 and 490.611, by corridor. It is printed under its own heading, never mixed with CMAP's 38 indicators; `onto2050-evidence-cards proposals` shows it.

`onto2050-evidence-cards show terminal-carload-transit` prints one card; `onto2050-evidence-cards build --source <clone>` rebuilds all cards from a fresh clone of CMAP's repository.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

The cards follow rules on published metadata, not a reading of each dataset. A card can miss a caveat that CMAP explains elsewhere, for example on its website. The snapshot is from CMAP's repository as of 4 September 2026; rebuild before relying on it.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/onto2050-evidence-cards`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
