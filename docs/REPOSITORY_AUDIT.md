# REPOSITORY_AUDIT.md — Foundation session (honest status)

No pre-existing repository was provided in this session. Nothing was inspected,
rewritten, or replaced. A NEW standalone reference engine was created from scratch:

    nf_membrane/core/hyperelastic.py   (compressible neo-Hookean, Simo-Pister type,
                                        polyconvex variant; analytic P, S, tau, sigma, A)

Decision gates from the mathematical specification (previous session):
  G1 compressible (J free argument)            : YES by construction, verified T8/T9
  G2 stress-energy consistency                 : YES, complex-step verified (T4, 2.9e-15)
  G3 consistent tangent dP/dF                  : YES analytic, complex-step verified (T5, 4.8e-16)
  G4 stress-free reference at F=I              : YES exactly (T1)

If the original project engine is supplied later, bind it through the same
energy/pk1/tangent contract and re-run tests/verify_core.py against it.
Environment: Python 3.10.9, numpy 2.2.6, scipy 1.15.3, pytest 7.4.4 (jax/autograd absent;
complex-step differentiation used as the independent machine-precision check).
