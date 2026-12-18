# DANALOU2026_DATA_AUDIT.md — Veolia AD (separate commercial membrane)
Zeinali Danalou S, et al. EST 60(30):21332-21344 (2026). DOI 10.1021/acs.est.6c02708.
SI uploaded (es6c02708_si_001.pdf, sha256 483561b2...); main text NOT uploaded.

## Table S3 — coupled resistance model (REAL data, danalou2026.csv)
bar | A_Support,SC (LMH/bar) | A_TFC (LMH/bar) | eps_s | K(eps_s) | Q (fitted, %)
0   | 93.14 | 2.44 | 0.181 | 0.76 | 0 (locked)
55  | 39.99 | 1.71 | 0.110 | 0.67 | 30.5
80  | 15.7  | 1.44 | 0.075 | 0.60 | 38.5
100 | 9.1   | 1.24 | 0.060 | 0.56 | 44.6
Classifications: A_Support,SC = derived_from_measurement (strain-corrected);
A_TFC = direct_measurement; eps_s = direct_measurement (Fig 4B);
K = model_derived (read from Ramon-Hoek 2012 Fig 4 at H=5); Q = FITTED, not measured.
Table S3 stops at 100 bar. The 0.96 LMH/bar at 150 bar is MAIN-TEXT (abstract), recorded separately.

## Table S1 — constant driving force 29.2 bar (423 psi)
compaction bar | osmotic psi | feed ppm | feed M: 55/377/32000/0.5; 80/737.3/59609/1.01;
100/1027.4/79433/1.37; 120/1317.5/98179/1.68; 150/1752.6/123695/2.12.
(Osmotic from bulk concentration; CP accounted separately. TMP = 29.2 bar constant.)

## Section S4 — model parameters
P_PA = 4.37e-20 m^2/(s.Pa) (intrinsic PA permeability, FITTED to 0-bar A_TFC=2.44, held constant).
Smooth: delta=50 nm, S=0.8. Nodule: wall=17 nm, S=2.5, back-void 35 nm, void fraction 0.20,
area mult 12.5, S_nodule,1=1.2e-14 m^2, N_nodules=2.08e14 m^-2. 90/10 nodule/smooth split.
R_nodule~3.2e25 vs R_pore~2.9e22 Pa.s.m^-3 (ratio ~1100; ~130 after 41% pore constriction).
Support pore radius 10.4 nm; skin 150 nm; aspect H=delta_smooth/r_p~5.
Support density -> ~0.85 g/cm^3 at 150 bar (Fig S6). Thickness n=500 (ImageJ InteredgeDistance).

## Scientific implications for our model
1. Bulk support permeability drops ~90% but TFC only ~49% (100 bar): bulk densification alone
   CANNOT explain the loss. Ramon-Hoek path-length penalty K(eps_s) + disconnected nodules needed.
2. Ramon-Hoek (2012) interlayer resistance + Xu (2024) interface layer = ESTABLISHED prior art.
   Interfacial coupling is NOT a novelty we can claim.
3. Q (disconnected-nodule fraction) is FITTED per pressure, NOT measured -> UNIDENTIFIABLE from
   permeance alone. Do NOT add it as a free constitutive parameter without independent
   nodule-connectivity data and a physical evolution law.
4. P_PA gives a REAL intrinsic PA permeability scale (cf. M9.5: synthetic k0 ~1000x too permeable).

## Still blocked
Davenport SI (Dx_eff/A_int derivation, Fig S2 12h, S3 recovery, S11). Davenport Fig 1B/5/6 and
Danalou main-text figure numeric points require digitisation (digitize_figure.py).
