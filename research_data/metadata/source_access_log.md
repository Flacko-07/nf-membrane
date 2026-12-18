# Source access log — M9.3 (updated after source review)
Six source PDFs are held in the local research workspace and checksummed in
metadata/raw_sha256.txt. They are intentionally omitted from the public Git repository;
the literature register retains stable source links and every derived dataset retains
the relevant source checksum.
Davenport: main uploaded (f6473b8a); SI STILL MISSING -> Dx_eff/A_int derivation, Fig S2(12h)/S3(recovery)/S11 blocked.
Xu: main+SI uploaded (38d01022/b914fd6e); Table S1/S3, Fig S5/S6 extracted; recoverable KV (SI eq16-17); tau0 discrepancy.
Wu: SI uploaded (930b019f); protocol conditions extracted; NOT comparable to A/B/C/D.
Cai: SI uploaded (0d5ad037); Tables S2-S4 + Lame params extracted; erratum=affiliation only.
Danalou: SI uploaded (483561b2); Table S3 (A_Support,SC/A_TFC/eps_s/K/Q at 0/55/80/100 bar), Table S1/S2, Section S4 extracted.
  Q is FITTED (not measured); P_PA=4.37e-20 m^2/(s.Pa) fitted to 0-bar; Ramon-Hoek(2012) interlayer model = prior art.
  S4.2 internal arithmetic inconsistency flagged (3.2e25/2.9e22 vs 2.9e25/3.5e22 in ratio paragraph).
Wang: open (prior). Wijmans: abstract only.
Remaining: Davenport SI; Davenport Fig1B/5/6 + Danalou main-text figure numeric points via digitize_figure.py.

## M9.16 source verification update (2026-12-18)
Ramon, Wong & Hoek (2012) author manuscript was retrieved from the Technion-hosted PDF
at the URL recorded in source_register.csv. Sections 2.1-2.2 and Eqs. (1)-(7) were
inspected. Eq. (7) follows from the square-array relation
epsilon=(pi/4)(R1/R2)^2 and longest path delta_L=delta+(sqrt(2)R2-R1), giving
delta_eff=delta+(1-epsilon)R1[sqrt(pi/(2 epsilon))-1]. The paper describes the
analytical law as a simplified trend model, not quantitatively accurate in general;
low porosity can materially increase its discrepancy from numerical solutions. This
supports existing limitation statements and does not independently validate A2.

Davenport et al. (2020) open author manuscript was checked via the NSF Public Access
Repository URL in source_register.csv. Main-text experimental descriptions and A2
Table 1 support the dataset definitions recorded in the project. Davenport SI was not
recovered in this audit; the authors' original effective-thickness worksheet or
geometry implementation therefore remains unavailable for inspection.
