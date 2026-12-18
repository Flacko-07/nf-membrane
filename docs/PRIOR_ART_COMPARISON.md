# PRIOR_ART_COMPARISON.md — M9.3 novelty assessment (hypotheses, not established claims)

| Aspect | Ours | Davenport 2020 | Xu 2024 | Wu 2025 | Cai 2026 | Danalou 2026 |
|---|---|---|---|---|---|---|
| Kinematics | finite-strain F=Fe Fv Fc | experimental | small-strain eps(t) | exp + MD | HF radial (Lame) | exp + uniaxial |
| Constitutive law | compressible NH (polyconvex) | none (measures) | KV creep compliance | none (MD) | Lame cylinder | resistance model |
| Viscoelasticity | Maxwell arm (recoverable) | observes recovery | Kelvin-Voigt | PA recovers | 3-stage | elastic+plastic |
| Irreversibility | explicit kappa (Perzyna+sat+hardening) | support irreversible | not explicit (KV recoverable)* | PSU irreversible | beyond stage 3 | plastic |
| Thermodynamics | Clausius-Duhem, D>=0 verified | n/a | not stated | n/a | n/a | n/a |
| Layer-specific | selective+support | support vs PA | support only (PA fixed) | both | substrate+LBL | support+interface |
| Transport | Darcy+KC (Model 1) | SD dense skin | MC MRTP + R-in-series | MD pore flow | NF permeance | R-in-series+interfacial |
| Interface | effective-stress continuity | surface-porosity path | interface layer ~400nm | flux friction | skin-in-pore | disconnected nodules |
| Pressure history | path-dependent kappa (synthetic) | instantaneous+12h | loading transient | transitions ~no change | monotonic | monotonic |
| Numerics | implicit+consistent tangent+41 tests+convergence | n/a | MC, no tangent reported | MD | Lame | R-model |
| Exp validation | NONE yet (synthetic) | own data | NF-90/SW-30 <=70 bar | own data | own HF data | Veolia AD <=150 bar |
*Xu KV recoverability vs any frozen-structure irreversibility must be verified in SI.

## What is NOT novel (established prior art)
- Coupling mechanics to transport; resistance-in-series (Xu, Danalou, Davenport).
- Viscoelastic compaction modelling (Xu KV; Hussain 2014; Kurokawa 1984).
- Interface-layer / interfacial-resistance concepts (Xu interface layer; Danalou disconnected
  nodules; Ramon-Hoek interlayer model; Davenport surface-porosity path).
- Support-dominant irreversible compaction with elastic PA (Davenport, Wu, Danalou).

## Candidate defensible contributions (VERIFY before asserting)
1. Objective FINITE-STRAIN multiplicative constitutive treatment with a thermodynamically
   admissible irreversible internal variable, vs small-strain recoverable KV (Xu). Verify Xu SI.
2. Consistent algorithmic tangent + rigorous numerical verification (complex-step, convergence,
   objectivity, dissipation) — uncommon in membrane compaction models.
3. PREDICTION under pressure histories not used for calibration (path dependence). CAUTION:
   Wu 2025 transitions did not notably change compaction; Davenport compaction near-instantaneous.
   Our synthetic path dependence (H=0.141) may be a model artefact unless validated; this is a
   falsification risk, not a confirmed novelty.
4. Coupling irreversible deformation to MEASURED interfacial transport accessibility within a
   verified thermodynamic framework. The coupling idea exists; the verified finite-strain
   irreversible realization may be new — confirm against Ramon-Hoek / Xu / Danalou.

## Honest bottom line
Originality must rest on (1)+(2) and a careful, validated treatment of (3)/(4), NOT on
"coupling mechanics to transport" or "viscoelastic compaction", which are established. The
pressure-history hypothesis remains unvalidated and is challenged by Wu/Davenport observations.
