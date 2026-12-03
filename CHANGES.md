# Changes made to Balmorel for this analysis

Balmorel version 5.03 (June 2024) with the public Balmorel_data repository. With the switches `ELYSHEAT` and `DKSCEN` not set, the model runs exactly as distributed.

## New add-ons (copy into `base/addons/`)

### `elysheat/` (switch `ELYSHEAT`)
| File | Content |
|---|---|
| `elysheat_pardeclare.inc` | Areas (`DK1_Large`, `DK2_Large`), recoverable heat 0.24 MWh/MWh, recovery cost 0.41 MEUR/MW heat, 25 years, 4%, 1.5% O&M; optional override file `data/ELYSHEAT_SETTINGS.inc`; result parameters |
| `elysheat_vardeclare.inc` | `VELYSH_T` (recovered heat, MW) and `VELYSHK` (recovery capacity, MW heat) |
| `elysheat_eqndecdef.inc` | `QELYSH_MAX`: recovered heat at most 0.24 times the electricity use of electricity-fuelled electrolysers in the area; `QELYSH_CAP`: recovered heat at most the recovery capacity |
| `elysheat_balbase4.inc` | Adds the two equations to model BALBASE4 |
| `elysheat_qheq.inc` | Recovered heat on the demand side of the heat balance QHEQ (it reduces what other units must supply) |
| `elysheat_qobj.inc` | Annual cost of recovery capacity (annuity plus fixed O&M) in the objective |
| `elysheat_output.inc` | Writes `ELYSHEAT_results.gdx` after the solve |

### `dkscen/` (switch `DKSCEN`, with sub-switches)
| File | Content |
|---|---|
| `dkscen_pardeclare.inc` | 35,000 MW offshore wind in DK1, 4,750 full load hours; optional override file `data/DKSCEN_SETTINGS.inc` |
| `dkscen_eqndecdef.inc` | `DKSCEN_OFFWIND`: offshore wind in DK1 (existing plus new) equals 35 GW, and no new offshore wind in DK2. `DKSCEN_ELYSFLH`: annual electricity use of each Danish area's electrolysers at most 4,750 h times their capacity |
| `dkscen_balbase4.inc` | Adds those equations to BALBASE4 |
| `dkscen_varloupfx.inc` | `DKSCEN_NOSMR`: hydrogen production from steam reforming (with or without CCS) fixed to zero |

## Edited Balmorel files (`hooks.patch`)
One guarded line, plus a comment line, before `$label endoffile` in each of:
`base/addons/_hooks/pardeclare.inc`, `vardeclare.inc`, `eqndecdef.inc`, `balbase4.inc`, `qheq.inc`, `qobj.inc`, `solveend.inc` (ELYSHEAT) and `pardeclare.inc`, `eqndecdef.inc`, `balbase4.inc`, `varloupfx.inc` (DKSCEN).

## Scenario folders (`scripts/setup_scenarios.py`)
For each scenario, copies `Balmorel.gms`, `cplex.op4` and `balopt.opt` from `base/model` and adds:
- `model/balopt.opt`: the switches at the end (`ELYSHEAT yes` or `no`; `DKSCEN`, `DKSCEN_OFFWIND`, `DKSCEN_NOSMR`, `DKSCEN_ELYSFLH` for the 2050 cases).
- `model/highs.op4`: HiGHS interior point method without crossover. Balmorel already asks for option file 4; without it HiGHS used dual simplex and a run took over 20 minutes instead of about 2.
- `data/C.inc` (DENMARK, GERMANY, NORWAY, SWEDEN), `Y.inc` (2050 or 2030), `S.inc` (S02, S15, S28, S41), `T.inc` (T073 to T095, every second hour).
- `data/HYDROGEN_AGKN.inc`: copy of the base file with the four `GNR_ELYS_ELEC_AEC_DH_*` rows commented out, so the dataset's own heat-coupled electrolyser is not an investment option and electrolyser heat is only handled by ELYSHEAT.

## Notes on the sensitivity cases
- **National target**: run with an earlier version of the DKSCEN offshore constraint, which fixed total Danish offshore wind at 35 GW and let the model choose between DK1 and DK2 sites (it chose about 24 GW in DK1 and 11 GW in DK2). The current add-on fixes DK1 only.
- **2030 reference**: run without DKSCEN and with an earlier version of ELYSHEAT that did not yet filter electrolysers on electricity as fuel. In the Danish areas only electricity-fuelled electrolysers exist, so the results are not affected.
- **No hour cap**: the main case without `DKSCEN_ELYSFLH`.

## Reporting note
Balmorel's `G_CAP_YCRAF` reports electrolyser capacity on a hydrogen output basis. All electrolyser capacities in this analysis are converted to electric input by dividing by the efficiency (`GDFE`).
