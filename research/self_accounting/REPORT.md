# Agentic energy & information ledger

**Question:** Is the energy of this build session (the agentic work that created this ledger) dominated (>50% of joules) by output tokens rather than by input/cache tokens?

| step | requests | tokens by model (in/cw/cr/out) | energy low–central–high (J) | local J | bits |
|---|---:|---|---|---:|---:|
| 01-explore-template | 3 | claude-sonnet-5-5: 6/67072/291820/3632 | 2,257 – 20,268 – 198,870 | 0.0 | – |
| 02-create-private-repo | 2 | claude-sonnet-5-5: 4/6456/249125/3603 | 1,534 – 12,412 – 101,104 | 0.0 | – |
| 03-implement-ledger-core | 5 | claude-sonnet-5-5: 9/18205/685876/19442 | 7,371 – 57,077 – 421,832 | 0.0 | – |
| 04-tests-lint-typecheck | 4 | claude-sonnet-5-5: 8/9268/612710/2802 | 1,701 – 15,190 – 147,850 | 0.0 | – |
| 05-cli-usage-export-orchestrator | 4 | claude-sonnet-5-5: 7/8225/645891/10191 | 4,164 – 33,197 – 262,097 | 0.0 | – |
| 06-docs-and-publish | 5 | claude-sonnet-5-5: 10/6320/848360/2145 | 1,711 – 16,088 – 168,924 | 0.0 | +0.003 |
| TOTAL | 23 | claude-sonnet-5-5: 44/115546/3333782/41815 | 18,738 – 154,232 – 1,300,677 | 0.0 | – |

**Total (central):** 154,232 J (42.84 Wh); band 18,738 J (5.20 Wh) … 1,300,677 J (361.30 Wh)
**Entropy reduction:** 0.003 bits (running estimate; gameable by overconfidence)
**Energy per bit:** 4.51e+07 J/bit (band 5.48e+06–3.81e+08); ≈ 1.57e+28× the Landauer limit (2.87e-21 J/bit)
**Note:** advisor model(s) ['claude-opus-5-5'] were configured; their tokens are not separately reported in the transcript `usage` and are NOT counted (lower bound).
**Energy coefficients are assumptions, not vendor measurements; see `infrastructure/ledger/energy.py`.**
