# A2 Tier-2 effective-thickness reconstruction using Ramon-Hoek (2012)

## Status

**Tier 2 calculation is now unblocked via the published Ramon, Wong & Hoek (2012) analytical scaling law (Eq. 7).** This is an independent reconstruction from the reported support surface porosity, modal pore radius and nominal selective-layer thickness. No fitted coefficient is used and no A1/SW30 commercial Fig. 1 data are read.

This does **not** prove that Davenport et al.'s inaccessible supplementary calculation used exactly this implementation, and it does not independently validate the idealized geometry experimentally. Ramon et al. explicitly describe Eq. 7 as a simplified analytical approximation intended primarily to capture qualitative trends; its low-porosity accuracy is limited. Treat the result as a source-based semi-quantitative reconstruction, not an exact geometric measurement.

## Source inputs

`a2_table1_source.csv` transcribes the A2-relevant rows of Davenport et al. (2020), Table 1, journal page 8. The paper's A2 data are the laboratory-fabricated PA TFC on a Sepro PS20 polysulfone support; “A2” is the project dataset alias, not a label printed in the article.

- Surface porosity, ε: calculated by Davenport from liquid-liquid porosimetry results (Table 1 footnote a; Section 2.6, Eq. 3).
- Pore radius, r: most abundant/modal pore size in the support PSD (Table 1 footnote b).
- Selective-layer thickness, Δx: 50.0 nm PA nodular-base thickness (Table 1 footnote c).
- Reported Δx_eff: supplementary-data calculation (Table 1 footnote d).
- A_obs: measured TFC water permeance (Table 1 footnote e; Fig. 5).
- A_int: Davenport's calculated intrinsic TFC permeance (Table 1 footnote d).

The pristine row is retained as a reference and has no A_obs/A_int values in Table 1. The four compacted A2 rows are 30, 70, 110 and 150 bar.

## Geometric relation

Ramon et al. (2012), Section 2.2, Eqs. (5)-(7), approximate the effective diffusion path by a porosity-weighted mixing rule between a short path and a longest path in a square-array pore geometry:

- `d_eff = ε d_S + (1−ε) d_L` (Eq. 5)
- `d_S = d` (shortest path)
- `d_L = d + (sqrt(2) R_2 − R_1)` (Eq. 6)
- `ε = (π/4)(R_1/R_2)^2` (square-array surface porosity relation)

Eliminating `R_2` gives their Eq. (7):

`d_eff = ε d + (1−ε)[d + sqrt(π R_1²/(2 ε)) − R_1]`

Equivalently:

`Δx_eff = Δx + (1−ε_s) r [sqrt(π/(2 ε_s)) − 1]`

The input mapping used here is `R_1 = r`, with `r` set to Davenport's reported most-abundant/modal PSD pore radius. This is a modelling correspondence: the real support has a pore-size distribution and is not a periodic square array.

Ramon et al.'s Eq. (4) gives `P_real/P_ideal = d/d_eff` for identical diffusivity and concentration difference. Applied to permeance, this yields `A_int = A_obs (Δx_eff/Δx)`, consistent with Davenport's definition in Table 1.

## Reproduced results

Using the reported mean inputs and no fitted parameter:

| State | ε_s (%) | r (nm) | Davenport Δx_eff (nm) | Ramon-Hoek Eq. 7 Δx_eff (nm) | Difference / Davenport SD |
|---|---:|---:|---:|---:|---:|
| Pristine | 60.9 | 6.5 | 51.5 ± 0.1 | 51.540 | +0.402 |
| 30 bar | 66.0 | 6.2 | 51.4 ± 1.3 | 51.144 | −0.197 |
| 70 bar | 11.6 | 6.1 | 64.7 ± 2.4 | 64.451 | −0.104 |
| 110 bar | 4.6 | 5.6 | 78.9 ± 9.9 | 75.876 | −0.305 |
| 150 bar | 2.2 | 5.8 | 93.5 ± 8.6 | 92.258 | −0.144 |

All five plug-in estimates are within one reported Davenport standard deviation of its tabulated calculated Δx_eff. This is consistency with the published table, not independent validation against direct Δx_eff measurements: Davenport identifies Δx_eff as calculated, not measured.

Using `A_int = A_obs × Δx_eff / Δx`, the reconstructed A_int values are:

| Pressure | Reconstructed A_int (LMH/bar) | Davenport reported A_int (LMH/bar) |
|---:|---:|---:|
| 30 bar | 1.2888 | 1.30 ± 0.03 |
| 70 bar | 1.2761 | 1.28 ± 0.05 |
| 110 bar | 1.3203 | 1.37 ± 0.17 |
| 150 bar | 1.3285 | 1.35 ± 0.12 |

The four reconstructed row values have a descriptive across-pressure CV of 1.92%. This is not a formal statistical test and does not prove that intrinsic PA permeance is pressure-independent.

## Uncertainty handling

The source CSV retains the reported mean ± SD values. The output CSV additionally reports a first-order delta-method SD for Δx_eff, using porosity and modal-radius SDs and assuming zero covariance. Davenport does not report their covariance; this uncertainty is therefore explicitly approximate and must not be treated as a confidence interval. The central-value comparison to Davenport's reported Δx_eff SD is kept separately.

## Important limitations

1. Ramon et al. state Eq. 7 is a simplified, intuitive approximation: it is useful for qualitative trends and only semi-quantitative at best. They report stronger discrepancy at low porosity; for low porosities around 0.01-0.05 and relatively thick films with `H = d/R_1 > 10`, Eq. 7 can over-predict scaled permeability by up to a factor of four. The A2 compacted data include ε = 0.022 and 0.046, while H is approximately 8.6-8.9 for those rows; those data are still in the low-porosity regime, so the caveat remains relevant.
2. The square-array idealization is not a measured support morphology. Equating its characteristic pore radius `R_1` to the modal PSD radius is an explicit mapping assumption.
3. Davenport reports that pores with radius below 5.3 nm could not be measured. The 110- and 150-bar modal radii (5.6 and 5.8 nm) are close to that lower measurement limit; possible PSD truncation should be remembered.
4. The pristine-to-30-bar porosity mean rises from 60.9% to 66.0%. Their reported SDs are 3.5 and 14.7 percentage points, so this mean increase is small relative to the combined reported spread; do not treat it as a statistically established reversal.
5. This package contains only Davenport Table 1 A2-relevant data. It excludes the commercial SW30 A1 Figure 1 measurements and the separate support-only Figure 5 right-axis measurements.
6. Davenport's supplementary data file was not recovered in this task. Thus this reproduces the geometric relation from the cited Ramon-Hoek paper; it does not independently audit Davenport's original supplementary worksheet/code.

## Reproduction

Run:

```bash
python3 reproduce_a2_tier2.py
```

The script reads only `a2_table1_source.csv` and writes `a2_ramonhoek_reproduction.csv`. It performs no web access and fits no parameters.

## References

1. D. M. Davenport, C. L. Ritt, R. Verbeke, M. Dickmann, W. Egger, I. F. J. Vankelecom, M. Elimelech, “Thin film composite membrane compaction in high-pressure reverse osmosis,” *Journal of Membrane Science* 610 (2020) 118268. DOI: 10.1016/j.memsci.2020.118268.
2. G. Z. Ramon, M. C. Y. Wong, E. M. V. Hoek, “Transport through composite membrane, Part 1: Is there an optimal support membrane?” *Journal of Membrane Science* 415–416 (2012) 298–305. DOI: 10.1016/j.memsci.2012.05.013.
