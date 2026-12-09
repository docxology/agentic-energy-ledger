# Agentic energy & information ledger

**Question:** What was the total energy (J) of the agentic work that created this repository?

| step | requests | tokens by model (in/cw/cr/out) | energy low–central–high (J) | local J | bits |
|---|---:|---|---|---:|---:|
| 01-explore-template | 3 | claude-sonnet-5-5: 6/67072/291820/3632 | 2,257 – 20,268 – 198,870 | 0.0 | – |
| 02-create-private-repo | 2 | claude-sonnet-5-5: 4/6456/249125/3603 | 1,534 – 12,412 – 101,104 | 0.0 | – |
| 03-implement-ledger-core | 5 | claude-sonnet-5-5: 9/18205/685876/19442 | 7,371 – 57,077 – 421,832 | 0.0 | – |
| 04-tests-lint-typecheck | 4 | claude-sonnet-5-5: 8/9268/612710/2802 | 1,701 – 15,190 – 147,850 | 0.0 | – |
| 05-cli-usage-export | 4 | claude-sonnet-5-5: 7/8225/645891/10191 | 4,164 – 33,197 – 262,097 | 0.0 | – |
| 06-docs-and-publish | 14 | claude-sonnet-5-5: 29/18855/2444982/7522 | 5,379 – 49,659 – 507,903 | 0.0 | – |
| 07-pr-ci-monitor-and-fix | 17 | claude-sonnet-5-5: 38/10970/3241881/3299 | 4,776 – 48,141 – 552,279 | 0.0 | – |
| 08-scope-standalone-rebuild | 11 | claude-sonnet-5-5: 22/20061/2259054/9264 | 5,763 – 51,752 – 507,943 | 0.0 | – |
| 09-restructure-and-library-extensions | 18 | claude-sonnet-5-5: 35/43513/4338046/39158 | 18,173 – 151,262 – 1,303,399 | 0.0 | – |
| 10-tests-and-coverage | 16 | claude-sonnet-5-5: 31/21929/4382290/8076 | 7,727 – 74,605 – 811,424 | 131.5 | – |
| 11-manuscript-and-metadata | 8 | claude-sonnet-5-5: 16/8406/2288586/5855 | 4,542 – 42,526 – 443,746 | 0.0 | – |
| 12-render-validate-debug | 6 | claude-sonnet-5-5: 11/9677/1770348/4982 | 3,698 – 34,364 – 354,814 | 568.8 | – |
| 13-trim-ci-docs-and-final-refresh | 8 | claude-sonnet-5-5: 15/12948/2454976/8314 | 5,587 – 50,969 – 512,401 | 0.0 | – |
| 14-visuals-authorship-cleanup | 25 | claude-sonnet-5-5: 52/44308/8313963/27435 | 18,687 – 170,935 – 1,725,159 | 0.0 | +1.018 |
| TOTAL | 141 | claude-sonnet-5-5: 283/299893/33979548/153575 | 91,359 – 812,356 – 7,850,821 | 700.4 | – |

**Total (central):** 813,056 J (225.85 Wh); band 92,060 J (25.57 Wh) … 7,851,522 J (2180.98 Wh)
**Entropy reduction:** 1.018 bits (running estimate; gameable by overconfidence)
**Energy per bit:** 7.99e+05 J/bit (band 9.04e+04–7.71e+06); ≈ 2.78e+26× the Landauer limit (2.87e-21 J/bit)
**Note:** advisor model(s) ['claude-opus-5-5'] were configured; their tokens are not separately reported in the transcript `usage` and are NOT counted (lower bound).
**Energy coefficients are assumptions, not vendor measurements; see `src/energy_ledger/energy.py`.**
