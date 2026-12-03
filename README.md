# How much electrolyser excess heat does an optimising energy system model use?

This project repeats a question from my PhD with a different kind of model. It follows on from my [excess heat and hydrogen portfolio](https://github.com/13beehabid/Electricity-prices-and-excess-heat-integration-for-Denmark-Decision-making-under-uncertainty). In the PhD and in parts 2 and 3 of that portfolio, electrolysers and their heat were studied with simulation (EnergyPLAN) and spreadsheet-style models where capacities are given. Here the open energy system model **Balmorel** decides investments and hourly operation itself, and can choose freely between electrolyser excess heat, heat pumps, electric boilers, CHP and heat storage in Danish district heating.

**Question.** When Balmorel can choose, how much electrolyser excess heat does it use in Danish district heating, where does it stop being worth it, and how does that compare with my EnergyPLAN results (benefit levelling off at about 30% utilisation) and with [part 2](https://github.com/13beehabid/Electricity-prices-and-excess-heat-integration-for-Denmark-Decision-making-under-uncertainty/tree/main/02_excess_heat) of the portfolio (about a quarter of the heat unused in summer)?

"Part 2" below always means that earlier project: an hourly simulation of what a district heating network can afford to pay for electrolyser excess heat.

This is a portfolio case built on the open Balmorel model and its public dataset. It does not use any utility's data, and the results depend on that dataset.

**Slides:** [PDF](presentation/Electrolyser%20excess%20heat%20-%20Balmorel%20-%20EnergyPLAN.pdf) (view in the browser) or [PowerPoint](presentation/Electrolyser%20excess%20heat%20-%20Balmorel%20-%20EnergyPLAN.pptx), 11 slides.

## Set-up

- **Model.** Balmorel 5.03 in BB4 mode (investments and operation optimised together, at least total cost), with the public Balmorel dataset and its hydrogen, heat transmission, industry and individual heating add-ons. Solved with HiGHS (interior point method), about two minutes per run.
- **Geography and time.** Denmark, Germany, Norway and Sweden. One day in each of four weeks (January, April, July, October), every second hour: 48 modelled hours, each standing for 182.5 hours of the year.
- **Scenario from the PhD (2050).** 35 GW of North Sea offshore wind connected to DK1 (Abid et al., Smart Energy 21 (2026) 100224), no hydrogen from natural gas, and Danish electrolysers limited to 4,750 full load hours so that they run in the cheapest hours (as in part 2).
- **Heat recovery.** In the two large network groups (DK1_Large and DK2_Large, the latter covering Copenhagen), the model can invest in heat recovery at 0.41 MEUR per MW of heat. Each hour it can recover up to 0.24 MWh of heat per MWh of electrolyser electricity (Danish Energy Agency technology data). Heat it does not use is cooled away.
- **Two runs per case**: without heat recovery and with heat recovery. The difference is the result.

| Case | Year | Offshore wind | Electrolyser hours | Role |
|---|---|---|---|---|
| Main | 2050 | 35 GW in DK1 | at most 4,750 h | Main result |
| No hour cap | 2050 | 35 GW in DK1 | free | Sensitivity |
| National target | 2050 | 35 GW in Denmark, model chooses DK1 or DK2 | free | Sensitivity |
| Dataset default | 2030 | dataset | free, steam reforming allowed | Reference |

### Inputs added to the Balmorel dataset

| Input | Value | Basis |
|---|---|---|
| Offshore wind in DK1 | 35 GW (2.65 GW existing plus new) | PhD and Smart Energy paper |
| Steam reforming of natural gas | not allowed (2050 cases) | Fossil-free hydrogen, as in the PhD scenarios |
| Electrolyser full load hours | at most 4,750 h a year | Part 2 and the Smart Energy paper (far-offshore wind) |
| Recoverable heat | 0.24 MWh per MWh electricity | Danish Energy Agency technology data |
| Heat recovery cost | 0.41 MEUR/MW heat, 25 years, 4%, 1.5% fixed O&M | Part 2: heat exchanger 0.1 MEUR/MW plus a 3 km pipe at 2.5 MEUR/km for 24 MW of heat |

Everything else (fuel and CO2 prices, demands, technology costs) comes from the Balmorel dataset. In 2050 it has natural gas at 3.0 EUR/GJ, a CO2 tax of 245 EUR/t and alkaline electrolysers at 74% efficiency and 0.5 MEUR/MW.

## What I changed in Balmorel

All changes are in two small add-ons, switched on per scenario. With the switches off, Balmorel runs exactly as distributed. See [CHANGES.md](CHANGES.md) for the full list.

- **[ELYSHEAT](balmorel/addons/elysheat/README.md)**: heat recovery capacity the model can invest in, a limit on recovered heat (0.24 times electrolyser electricity, and at most the recovery capacity), recovered heat added to the district heating balance, and a results file. It replaces Balmorel's own heat-coupled electrolyser, which forces all heat into the network so that unused heat cannot appear.
- **[DKSCEN](balmorel/addons/dkscen/README.md)**: the scenario constraints from the PhD (35 GW offshore wind in DK1, no steam reforming, 4,750 h electrolyser cap).
- **[hooks.patch](balmorel/hooks.patch)**: one guarded `$include` line per Balmorel hook file, so the add-ons are only read when switched on.

## Results

![Heat supply](figures/fig1_heat_supply_2050.png)

- With heat recovery, electrolyser heat is the largest source in both network groups: 6.5 TWh in DK1 and 4.6 TWh in Copenhagen.
- Heat pumps and electric boilers drop to zero. They use the same cheap, windy hours as the electrolysers, so recovered heat is the cheaper option.
- CHP output falls from 12.1 to 6.5 TWh, and short-term heat storage is used more to spread the heat over the day.

![Heat by quarter](figures/fig2_heat_by_quarter_2050.png)

- Over the year the model uses 11.1 of 43.4 TWh of available electrolyser heat: **26%** (19% in DK1, 47% in Copenhagen).
- In January 93 to 100% is used, in July about 2%. Electrolysers run hardest when power is cheap, which is when heat demand is lowest.
- The summer surplus, not electrolyser size, sets the ceiling.

![Share used](figures/fig3_share_used_by_case.png)

- In all three 2050 cases 26 to 27% of the heat is used, close to the roughly 30% at which the benefit levels off in my EnergyPLAN analysis.
- With little electrolysis heat (2030, 2.3 TWh) 76% is used: the share falls as the heat volume grows.
- The result holds with and without the electrolyser hour cap, and with offshore wind in DK1 only or across Denmark.

![Hydrogen 2030](figures/fig4_hydrogen_2030.png)

- In 2030, with cheap gas and CO2 capture in the dataset, steam reforming supplies most Danish hydrogen and electrolysers barely run.
- Heat recovery makes electrolysis competitive for another 5.6 TWh of hydrogen: the heat can tip the investment.
- A network that invests in heat recovery is betting on the hydrogen market, the same counterparty risk part 2 found for the electrolyser's operating life.

### Summary of the 2050 cases

| | Main | No hour cap | National target |
|---|---|---|---|
| Danish electrolysers, with heat recovery (GW electric) | 38.0 | 35.9 | 32.9 |
| Electrolyser heat available (TWh) | 43.4 | 50.1 | 48.3 |
| Electrolyser heat used (TWh) | 11.1 | 13.3 | 13.0 |
| Share used | 26% | 27% | 27% |
| Heat recovery built (GW heat) | 2.5 | 2.8 | 3.4 |
| System cost saving (MEUR/year) | 173 | 204 | 231 |
| Saving per MWh of heat used (EUR/MWh) | 16 | 15 | 18 |
| Hydrogen exported to Germany (TWh) | 105 | 124 | 118 |

## Comparison with the PhD and part 2

| Measure | Earlier work | Balmorel, 2050 main case |
|---|---|---|
| Share of electrolysis heat used | about 30%, levelling off (Smart Energy paper, EnergyPLAN, 2045) | 26% |
| Electrolysis heat available | about 5 TWh potential (paper) | 43 TWh |
| Danish electrolysers | 35 GW, sized to the offshore wind (paper) | 38 GW electric, chosen by the model |
| Hydrogen exported to Germany | about 55 TWh, 1.65 Mt (paper) | 105 TWh |
| Value of the heat | break-even 21 EUR/MWh, P10 to P90 7 to 31 (part 2, low-temperature network) | 16 EUR per MWh used |

- **Agrees.** The share used stays near 30% although Balmorel has about eight times more electrolysis heat, so the ceiling comes from the heat demand side. Two different methods give a heat value in the same range.
- **New.** The loss is mainly seasonal. Heat value moves electrolysers towards large heat networks (about 2 GW more in the Copenhagen area), in line with part 2's finding that distance to the network is the main design lever. Electrolyser heat and heat pumps are substitutes.
- **Differs.** Balmorel produces almost twice the hydrogen of the paper, mainly because of higher 2050 efficiency, extra onshore wind and solar, and uncapped German demand. Part 2 treated waste incineration as must-run; the Balmorel dataset does not.

## Limitations

- 48 modelled hours stand for a year. Multi-day calm periods are missed, and heat storage cannot move summer heat to winter. The direction of the results is robust; the exact percentages are not.
- Waste incineration is not must-run in this dataset, which leaves more room for electrolyser heat than in reality.
- DK1_Large and DK2_Large are aggregated areas, not real networks. Heat is assumed usable directly (no booster heat pump), the favourable case in part 2.
- No offshore electrolysis or island hub: the DK1 offshore sites connect straight to DK1.
- Hydrogen export to Germany is not capped.
- The main case is 2050; the Smart Energy paper uses 2045.
- No uncertainty analysis yet. Each run takes about two minutes, so a Latin Hypercube set of runs over fuel, CO2 and heat recovery costs, as in parts 2 and 3, is the natural next step.

## Files

```
balmorel/addons/elysheat/   heat recovery add-on
balmorel/addons/dkscen/     scenario constraints from the PhD
balmorel/hooks.patch        guarded include lines for Balmorel's hook files
scripts/setup_scenarios.py  creates the scenario folders in a Balmorel installation
scripts/extract_results.py  reads the result files (GDX) and writes the CSV tables
scripts/make_figures.py     draws the figures from the CSV tables
results/                    CSV tables behind every number above
figures/                    the four figures
presentation/               slide deck with the results (PDF, and PowerPoint with think-cell charts)
CHANGES.md                  every change made to Balmorel
```

## Run it

1. Install GAMS with a licence that solves large LPs (the free personal licence with HiGHS works). Clone [Balmorel](https://github.com/balmorelcommunity/Balmorel) and put [Balmorel_data](https://github.com/balmorelcommunity/Balmorel_data) in `base/data`.
2. Copy `balmorel/addons/elysheat` and `balmorel/addons/dkscen` into `base/addons/`, then run `git apply hooks.patch` in the Balmorel folder.
3. `python scripts/setup_scenarios.py <balmorel folder>` (see the script header for the sensitivity cases), then run `Balmorel.gms` in each scenario's `model` folder.
4. Copy each case's `MainResults.gdx` and `ELYSHEAT_results.gdx` into a runs folder as described in `extract_results.py`, then:

```bash
pip install "gamsapi[transfer]" gamspy_base pandas matplotlib
python scripts/extract_results.py <runs folder> results
python scripts/make_figures.py
```

## Sources

- Balmorel model and data: [balmorelcommunity on GitHub](https://github.com/balmorelcommunity) and the [Balmorel documentation](https://balmorelcommunity.github.io/Balmorel/).
- Abid H, Mathiesen BV, Skov IR, Østergaard PA. *The future of Danish offshore wind: Integration and export strategies for energy hubs in the North Sea.* Smart Energy 21 (2026) 100224. https://doi.org/10.1016/j.segy.2025.100224
- Abid H. *Large-scale integration of offshore wind power in energy systems: a case of the Danish North Sea energy hubs.* PhD thesis, Aalborg University, 2025.
- Danish Energy Agency, technology data for renewable fuels (electrolysis heat recovery).
