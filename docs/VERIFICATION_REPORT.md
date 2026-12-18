# VERIFICATION_REPORT.md — foundation session (all values computed, not assumed)

## Core engine: tests/verify_core.py — 9/9 PASS (40 random F per test, seed 42)
T1 reference state            |Psi(I)|=0, ||P(I)||=0 (exact)
T2 objectivity                max rel: energy 6.6e-15, P 5.6e-15, sigma 5.2e-15
T3 isotropy                   max rel: energy 3.0e-15, S 1.0e-14
T4 P = dPsi/dF (complex-step) max rel err 2.9e-15
T5 A = dP/dF  (complex-step)  max rel err 4.8e-16
T6 symmetries                 S 1.7e-16, tau 2.4e-16, A major 0.0
T7 small-strain Lame limit    rel err 6.87e-3 / 6.90e-4 / 6.90e-5 / 6.90e-6
                              at eps=1e-2..1e-5 -> clean O(eps), exact (lam, mu)
T8 confined closed form       5.1e-16; sigma33=P33 identity exact; cs 9.7e-16
T9 volumetric limits          hydrostatic 6.2e-16; Psi>=0; Psi(0.001)=4.29e7,
                              Psi(10)=2.42e8 Pa; pressure sign correct

## Membrane base: tests/verify_membrane_base.py — 6/6 PASS
M1 kappa bounds+monotonicity (20000 random drives); M2 no reversal on unloading;
M3 implicit-Euler 1st order vs exact kappa(t); M4 porosity/permeability limits;
M5 layered resistance exact + effective-stress profile; M6 protocols matched.

## Benchmark: benchmarks/elastic_two_layer.py (SYNTHETIC parameters, elastic-only)
dp=1e6 Pa, mu_w=8.9e-4 Pa.s, 8 cells/layer, staggered 39 iterations.
Convergence: |dq|/q = 8.4e-15; force residual 3.6e-7 Pa; closure 0.0 Pa;
Newton vs exact confined solution: max |dlambda| = 2.4e-14.
Results: selective h/H=0.999671 (k/k0 0.982-0.999); support h/H=0.949568
(phi 0.5715-0.5856, k/k0 0.753-0.867); sigma' from -2.87e4 Pa (feed cell) to
-9.65e5 Pa (support cell); Lp/Lp0 = 0.9158; Lp0=1011.2, Lp=926.1 LMH/bar.
Interpretation: elastic baseline shows instantaneous, recoverable, history-INDEPENDENT
compaction; ~8.4% permeance loss at 10 bar purely from elastic pore closure.
No experimental validation is claimed anywhere in this report.

## Cross-machine reproduction (user host "Naval", Debian, python3)
Core 9/9, membrane-base 6/6, elastic benchmark identical to sandbox:
Lp/Lp0=0.915797, 39 iterations, force residual 3.644e-07 Pa, closure 0.0,
Newton vs exact 2.409e-14. Objectivity/cs residuals differ at 1e-15 (BLAS
rounding across machines); all deterministic quantities match exactly.

## Milestone 3: tests/verify_viscoelastic.py — 9/9 PASS (seed 7)
V1 elastic limits exact; frozen rate 1.8e-25. V2 reference exact 0.
V3 objectivity/M/D max rel 5.0e-15. V4 cs stress 8.7e-16.
V5 min D=3.29e-3 W/m^3 >= 0; identity rel 4.5e-14; total 9.75e3 J/m^3.
V6 err dt=2/1/0.5: 1.27e-4/6.62e-5/3.59e-5; dt=0.1: 1.15e-5.
V7 recovery: ev_res=-1.49e-8, P33_res=2.97e-2 Pa (no permanent set).
V8 tangent vs FD 9.3e-11. V9 orders 1.02/1.04/1.10.

## Benchmark: benchmarks/visco_relaxation.py (SYNTHETIC, reversible)
tau=200 s, dt=1 s. lam0=0.95: P33 -1.0776e6 -> -1.0110e6 Pa (5 tau);
E_diss=3.413e3 J/m^3; after unload+15 tau rest P33_res=2.1e-2 Pa ~ 0.
lam0=0.9999 analytic rel err 1.15e-4/9.94e-5/5.82e-5 at tau/2tau/5tau.

## Milestone 4: tests/verify_compaction.py — 11/11 PASS (seed 11)
C1 eta_k->inf == reversible (7.8e-18). C3 objectivity max rel 1.1e-14.
C4 P=dPsi/dF (1.3e-15) AND A=-dPsi/dk (3.0e-15). C5 kappa monotone+bounded
(3000 steps, min dk=0, max k=0.330<=0.5596). C6 frozen at zero stress.
C7 Dv,Dk>=0 cycling, identity 4.6e-14, Ek=3.44e4 J/m^3. C8 stress-free
compacted state exact. C9 orders 1.10/1.22. C10 tangent vs FD 6.9e-11.
C11 relaxed target ev=(2/3)ln lam: 2.8e-10.

## CORRECTION (caught by verification)
"residual thickness = e^{-kappa}" is WRONG under lateral confinement with
isochoric viscous flow. True stress-free compacted state: F=e^{-kappa/3}I
(unconstrained). Confined relaxed state: ev=(2/3)ln(lam), residual lateral
stress, lam_res != e^{-kappa}. Tests C8/C11 encode the correct physics.

## Benchmark: benchmarks/history_dependence.py (SYNTHETIC)
k_probe/k0 across A,B,C,D1,D2,D3: elastic 0.9718 (H=0); reversible 0.9808 (H=0);
full 0.5504/0.6963/0.7193/0.9075/0.6785/0.5506 (H=0.357044).
kappa_T(full): A=0.15524 B=0.09489 C=0.08625 D1=0.02221 D2=0.10172 D3=0.15519.
dt sensitivity kappa_T(A)=0.155206/0.155242/0.155260/0.155269 (dt=10/5/2.5/1.25).
eta_k=5e9 gives kappa_T(A)=0.239 (more compaction, still<kmax); 2e10 used for table.
INTERPRETATION: identical max pressure + duration, 35.7% residual-permeability
spread from protocol alone in the full model; zero in both baselines. First
numerical evidence for the hypothesis (material-point, synthetic; NOT validation).

## Milestone 5: tests/verify_layered.py — 6/6 PASS
L1 elastic reproduction Lp/Lp0=0.915797 EXACT (ties to elastic_two_layer foundation).
L2 effective-stress profile -2.87e4 (feed) -> -9.65e5 Pa (support), monotone.
L3 closure 2.3e-10, force_res 1.2e-5 Pa. L4 history-consistency 2.1e-14 (no over-integration).
L5 kappa monotone+bounded, k>0, phi in (0,1). L6 refinement N8=0.915797, N16=0.915799.

## Membrane benchmark (reduced sandbox demo: N=2, dt=30, T=3600, rest=1800)
Lp_probe/Lp0: elastic 0.991474 (H=0); reversible 0.994221/0.994222 (H=1e-6, numerical);
full A/B/C/D1 = 0.8777/0.8848/0.9316/0.9647 (H=0.086965).
kappa_support(full): A=0.0891 B=0.0830 C=0.0439 D1=0.0186 (monotone in exposure).
Full 6-protocol x 3-baseline config (N=4, dt=10, T=7200) in layered_history.py main().
OPEN: selective-layer Darcy is a homogenized idealization (dense skin may need
solution-diffusion); synthetic parameters, NOT experimental validation.

## Milestone 5/6 FULL membrane benchmark (user host, N=4, dt=10, T=7200, rest=3600)
Lp_probe/Lp0: elastic 0.991474 (H=0.000000); reversible 0.994218 (H=0.000000);
full A/B/C/D1/D2/D3 = 0.822606/0.884803/0.893786/0.963684/0.877921/0.822721 (H=0.141078).
kappa_support: A=0.14537 B=0.08893 C=0.08085 D1=0.02062 D2=0.09525 D3=0.14526.
h2/H2: A=0.90442 D1=0.98590. Reversible spread -> exactly 0 at 18 tau rest (confirms
finite-rest discretization explanation). Cycling C compactes less than sustained B.
Hypothesis supported at membrane level (synthetic; NOT experimental validation).

## Milestone 8 convergence study (sandbox-verified subset)
Material-point kappa_T (T=7200): dt=40..1.25 -> 0.154990..0.155269, orders 1.05-1.58.
Membrane time refinement (reduced T=1800, N=2): Lp/Lp0 0.920907/0.920733/0.920658/0.920620
(dt=40/20/10/5), first-order. Cell refinement N=2->4: 0.920733->0.920829 (converging).
Full N=4, T=7200 study in convergence_study.py for the user host.

## Milestone 8 FULL convergence (user host)
Membrane time refinement (N=4, T=7200): Lp/Lp0 0.822836/0.822690/0.822606/0.822564
(dt=40/20/10/5), first order. kappa_sup -> 0.14540.
Cell refinement (dt=10, T=7200): integral Lp/Lp0 ~2nd order in N (0.822245/0.822606/
0.822697/0.822719, N=2/4/8/16); peak kappa_sup ~1st order (0.13584/0.14537/0.15025/
0.15272) -- boundary-cell-centre sampling. Local peak compaction needs finer resolution.

## Open issue O1: selective-layer transport sensitivity
Literature: solution-diffusion (Wijmans & Baker, JMS 107:1-21, 1995); pore-flow challenge
(Wang et al., Sci. Adv. 2023). Dense-skin limit R1>>R2 bracketed by lowering k0_sel.
Reduced config (N=2, dt=40, T=3600): R1/R2=1/10/100 ->
  kappa spread (A-D1) = 0.0708/0.0788/0.0805 (GROWS: compaction history dependence robust);
  Lp spread H = 0.0874/0.0480/0.0372 (SHRINKS: dense skin masks support compaction in permeance).
CONCLUSION: hypothesis robust in kappa/deformation; permeance signature is resistance-
partition-dependent. Calibration targets: Davenport et al. 2020; Wu et al. 2025 (TMP/flux).
