# ELYSHEAT add-on: electrolyser excess heat to district heating

Small add-on written for a portfolio case (Hamza Abid, 2026). BB4 only. Switched on with `$setglobal ELYSHEAT yes` in a scenario's `model/balopt.opt`. When the switch is not set, Balmorel runs exactly as before.

What it adds, for each area in `ELYSHEAT_A` (default DK1_Large and DK2_Large):

- `VELYSHK(Y,A)`: heat recovery capacity (MW heat) the model can invest in. Cost: `ELYSHEAT_INVCOST` (MEUR/MW heat) times annuity plus fixed O&M.
- `VELYSH_T(Y,A,S,T)`: heat recovered and delivered to the district heating network (MW).
- `QELYSH_MAX`: recovered heat <= `ELYSHEAT_FRAC` x electricity use of plain electrolysers (GDTYPE HYDROGEN_GETOH2) in the area.
- `QELYSH_CAP`: recovered heat <= recovery capacity.
- In the heat balance (QHEQ), recovered heat reduces what other units must supply. Heat that is not recovered is assumed to be cooled away; it is reported as unused.

Defaults (override per scenario in `data/ELYSHEAT_SETTINGS.inc`, e.g. `ELYSHEAT_FRAC = 0.2;`):

| Setting | Default | Basis |
|---|---|---|
| ELYSHEAT_FRAC | 0.24 MWh/MWh | Danish Energy Agency technology data, alkaline electrolysis |
| ELYSHEAT_INVCOST | 0.41 MEUR/MW heat | Heat exchanger 0.1 MEUR/MW plus 3 km pipe at 2.5 MEUR/km for a 100 MW electrolyser (24 MW heat), as in part 2 of the portfolio |
| ELYSHEAT_LIFE | 25 years | |
| ELYSHEAT_RATE | 4% | Danish socio-economic discount rate, as in part 2 |
| ELYSHEAT_FOM | 1.5% of investment per year | |

Output: `ELYSHEAT_results.gdx` in the scenario's model folder (available and used heat by area and hour, annual totals, recovery capacity, settings).

Simplifications: recovery capacity is a single-year decision (no accumulation over model years); heat is used directly (low-temperature connection), no booster heat pump.
