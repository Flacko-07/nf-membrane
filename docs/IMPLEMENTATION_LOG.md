# IMPLEMENTATION_LOG.md

## Session: foundation ("begin from the base")
Created from scratch (no repo supplied): core engine, membrane base modules,
nine-test core verification, six-test membrane verification, elastic two-layer benchmark.

Decision records:
- Energy: Psi = mu/2(I1-3) - mu ln J + lam/4 (J^2 - 1 - 2 ln J). CHOSEN over the
  (ln J)^2 volumetric variant because that variant is convex in J only for
  J < exp(1+mu/lam); this variant is polyconvex for all J>0 (mu,lam>0).
  Both share the exact Lame limit and stress-free reference.
- Independent derivatives: complex-step (h=1e-20), valid because every operation
  (det, inv, log, polynomials) is analytic. Finite differences NOT used as a substitute.
- Confined compression admits the closed form P33 = (mu+lam/2)(lambda - 1/lambda);
  used as an exact per-cell benchmark for the Newton solver.
- Effective stress: sigma'(x) = p(x) - p_f derived from total momentum + Terzaghi
  (alpha=1). TMP is NOT applied as a uniform solid stress.
- Bug found and fixed during the session: LMH conversion constant (1 LMH = 2.7778e-7 m/s,
  not 2.7778e-3). Newton cell tolerance tightened 1e-9 -> 1e-12 relative after residual
  monitoring showed it dominated the force residual.

Status: foundation VERIFIED (9/9 core, 6/6 membrane-base). Elastic baseline benchmark
computed. Viscoelastic extension (Milestone 3) NOT yet implemented.

## Session: Milestone 3 (viscoelastic extension)
- User host reproduced foundation exactly (9/9, 6/6, benchmark identical).
- Added core/viscoelastic.py: multiplicative split, one Maxwell arm, isochoric
  flow L_v = dev(M_neq)/(2 eta_D); both branches reuse core/hyperelastic unchanged.
- 1D confined: ev_dot=(M33-M11)/(3 eta_D); implicit Euler, complex-step Newton
  Jacobian; discrete dissipation exactly (M33-M11)^2/(3 eta_D) >= 0.
- Consistent algorithmic tangent via implicit function theorem + complex-step;
  FD used only as independent check (9.3e-11).
- Verified BEFORE compaction: 9/9 incl. analytic relaxation (tau=eta_D/mu_neq),
  full recovery (no permanent set), objectivity, D>=0. kappa NOT active yet.
- No existing file modified.

## Session: Milestone 4 (irreversible compaction) — hypothesis demonstrated
- core/visco_compaction.py: F=F_e F_v F_c; both branches anchored to F_c;
  Psi += H_c k^2/2; A_k=-(tr M_eq+tr M_neq)/3 - H_c k;
  k_dot=(1-k/kmax)<A_k>_+/eta_k. Stress- and strain-controlled implicit updates.
- Two solver bugs fixed by verification (no suppression): stress-residual scale
  at sig=0; kappa bracket on iterates -> Armijo + bounds verified at the root.
- Physics correction: residual thickness != e^{-kappa} under confinement.
- 11/11 tests; history_dependence H=0.357 (full) vs 0 (baselines).
- No existing verified file modified. Next: Milestone 5 (two-layer BVP, full model).

## Session: Milestone 5 (two-layer BVP, full model)
- membrane/layered.py: coupled mechanics+Darcy, secant-accelerated staggered solve,
  history-consistent (internal vars integrated from t^n once per step; verified L4).
- Reuses core.visco_compaction + membrane.{compaction,transport}; no duplication.
- 6/6 solver tests; elastic limit reproduces foundation exactly.
- Membrane-level history dependence demonstrated (reduced demo H=0.087 full vs ~0 baselines).
- Secant acceleration cut inner iterations 26->9 (no physics change).
- Next: formal refinement studies, literature calibration (validation), resolve
  selective-layer transport model, then 2D. No existing verified file modified.
