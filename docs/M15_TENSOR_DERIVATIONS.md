# M15 tensor derivations and conventions

## Configurations and kinematics

Vectors are columns. `F = dx/dX` maps reference to current configuration and `J=det(F)>0`. With `F=Fe Fv Fc`, the M2 scalar compaction factor is `Fc=exp(-kappa/3) I`. This work only provides tensor utilities; it does not change how M2 orders, evolves or calibrates its internal variables.

`C=F^T F` is the right Cauchy–Green tensor and material; `B=F F^T` is the left Cauchy–Green tensor and spatial. Both are symmetric positive definite for nonsingular orientation-preserving `F`. `E=(C-I)/2` is Green–Lagrange strain. Given `Fdot`, `L=Fdot F^-1`; `d=(L+L^T)/2` and `w=(L-L^T)/2` are spatial rate of deformation and spin. These measures are not interchangeable.

## Stress maps

For an energy per reference volume `Psi(F)`, `P=dPsi/dF`. The pull-back and push-forward maps are:

```
S = F^-1 P                    second Piola–Kirchhoff, material
tau = P F^T                   Kirchhoff, spatial
sigma = tau/J                 Cauchy, spatial
M = F^T P = C S               Mandel, material representation
```

For isotropic hyperelasticity, `S`, `M`, `tau` and `sigma` are symmetric; `P` is not generally symmetric. The mechanical power identities are `P:Fdot = S:Edot = tau:d = J sigma:d`, with `Edot=sym(F^T Fdot)`. The code reports the current power converted to reference volume as `J sigma:d`.

## Tangents

The material tangent is `A_iJkL = partial P_iJ / partial F_kL`. `mechanics.material_tangent` computes it independently by complex step; `core.hyperelastic.tangent` remains the closed-form reference. The spatial push-forward implemented here is:

```
c_ijkl = (1/J) F_jJ F_lL A_iJkL
```

This has four spatial slots and transforms as a fourth-order spatial tensor under a superposed rotation. It is the push-forward of `dP/dF`, not the complete tangent for a selected Jaumann, Green–Naghdi or other objective stress rate; those rates add stress-dependent terms and are outside this prototype.

## Rotation laws

For a superposed proper spatial rotation `Q`, `F'=QF`, `C'=C`, `B'=QBQ^T`, `P'=QP`, `S'=S`, and `sigma'=Q sigma Q^T`. A second-order spatial tensor maps as `T'=QTQ^T`; a fourth-order tensor maps as `C'ijkl=Qia Qjb Qkc Qld Cabcd`. The tensor-network input uses relative edge vectors only, so translations cancel. Its output tensor is assembled from isotropic identity and edge dyads and obeys the same rank-2 law.

## Exploratory transverse isotropy

Let `A=a0 outer a0`, with unit reference direction `a0`, and `I4=A:C`. The illustrative tension-only addition is:

```
Psi_f = k1/(2 k2) ( exp(k2 <I4-1>_+^2) - 1 )
Pf = 2 k1 <I4-1>_+ exp(k2 <I4-1>_+^2) F A
```

For `k2=0`, use the continuous energy limit `Psi_f=k1/2 <I4-1>_+^2`; `k1,k2>=0`. This term vanishes with zero first derivative at `F=I`, is objective because `I4` uses `C`, and is invariant under reference rotations that preserve `a0`. Positive energy and these symmetry checks do not prove polyconvexity, a unique physical fiber mechanism or relevance to an NF/RO product. No directional evidence supports adding it to M2.
