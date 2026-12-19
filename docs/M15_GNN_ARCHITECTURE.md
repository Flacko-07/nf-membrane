# M15 GNN architectures and training record

## Implemented models

All three models use PyTorch native tensor operations and scatter/index aggregation; PyTorch Geometric and e3nn are not required. Scalar message networks consume only invariant node/edge channels. The models are:

1. **Conventional scalar MPNN.** Scalar message passing followed by `softplus` scalar readout `k`; transport output is `K=k I`. It is rotation invariant but cannot represent anisotropy.
2. **Equivariant tensor MPNN.** Invariant scalar message passing determines nonnegative edge gates. `K=k0 I + mean_e(w_e n_e outer n_e)`. This obeys `K'=QKQ^T` and is strictly positive definite because `k0>0`.
3. **Tensorial MPNN.** Propagates symmetric rank-2 states built from trace-free edge dyads. Invariant contractions of these states condition the scalar edge gates. Its final positive isotropic-plus-dyad construction enforces symmetry and strict positive definiteness at model level, not via post-hoc clipping.

These are purpose-built compact prototypes, not reproductions of Tensor Field Networks or published e3nn architectures. The dyadic constructions are reflection-even as well as rotation-equivariant. All outputs are spatial permeability tensors. No model returns a stress or constitutive tangent.

## Training and splits

Run `python -m research.m15_tensorial_gnn.train_benchmark` (or `py -3.14 -m ...` on Windows). The run fixes Python/NumPy/Torch seeds, enables deterministic Torch algorithms, uses float32 model training and float64 NumPy graph labels, full disjoint-graph batches, AdamW (`lr=0.002`, `weight_decay=1e-5`), 48 hidden channels, three message-passing layers, gradient-norm clipping at 10, max 120 epochs and patience 18. Parent graphs, rather than rows/states, are split 2/3 train, 1/6 validation and 1/6 test. The validation-selected tensorial member is chosen only by validation loss.

Three tensorial random initializations provide a seed-spread diagnostic. A 1000-replicate cluster bootstrap resamples the eight held-out parent graphs, keeping all states of each parent together. Neither procedure quantifies experimental measurement uncertainty. The held-out topology test is within the sampled synthetic radius/deformation distribution; a separate larger-radius, stronger-compaction test records synthetic distribution-shift performance.

Training runtime, process peak resident memory, Python/NumPy/SciPy/PyTorch versions and CPU/CUDA status are recorded in `results/m15/benchmark_results.json`. This run used CPU even though CUDA was available. The measured process high-water working set was 1,095,155,712 bytes (about 1.02 GiB), including imports and data. Full-batch training fits on the available workstation for the current 192-sample/48-parent dataset; scaling to image-derived pore networks is unmeasured.

## Reproduction and artifacts

From repository root:

```bash
py -3.14 -m research.m15_tensorial_gnn.verify_m15
py -3.14 -m research.m15_tensorial_gnn.train_benchmark
```

The first command writes `results/m15/verification.json`; the second regenerates `synthetic_pore_benchmark.npz`, `dataset_manifest.json`, `test_predictions.csv` and `benchmark_results.json`. The NPZ contains arrays only and does not use pickle. Exact sample split IDs and all seeds are stored in the manifest and benchmark result JSON.
