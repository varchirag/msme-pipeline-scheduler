# Task 2 — Penalty Function Design

We extend the provided base penalty P_base(σ) = Σ_i w_i × σ(i) (0-based slots +1 if desired) with two domain-grounded terms: load imbalance across slots and GPU fragmentation.

Definitions
- Let σ assign each task i to slot s=σ(i), where s ∈ {0,...,K-1}.
- For slot s and resource dimension k (k=1..d) define utilization
  u_{s,k}(σ) = Σ_{i:σ(i)=s} r_i[k]
- Slot capacity C_{s,k} given in instance.

Penalty terms
1) Base delay term (given):
   P_base(σ) = Σ_{i=1..n} w_i × (σ(i)+1)

2) Load imbalance term:
   For each dimension k compute normalized slot utilization v_{s,k} = u_{s,k} / C_{s,k} (treat C_{s,k}=0 → v_{s,k}=0).
   Define imbalance_k(σ) = Var_s(v_{s,k}) = (1/K) Σ_{s} (v_{s,k} - μ_k)^2 where μ_k = (1/K) Σ_s v_{s,k}.
   Imbalance(σ) = α × Σ_{k=1..d} imbalance_k(σ) for α > 0 a tunable scalar.

3) GPU fragmentation term:
   Let g denote the GPU dimension index (g=3 in 1-based, 2 in 0-based). Define per-slot leftover GPU l_s = C_{s,g} - u_{s,g}.
   Fragmentation(σ) = β × Σ_{s=0..K-1} l_s(σ), with β > 0 a tunable scalar.

Combined penalty
P(σ) = P_base(σ) + Imbalance(σ) + Fragmentation(σ)

Properties
- Polynomial-time computable: computing u_{s,k} for all s,k takes O(n·d) time, variances O(K·d) — total polynomial.
- Monotonic meaning: increasing slot indices for high-weight tasks increases P_base; more uneven resource distributions increase variance and thus Imbalance; leaving GPU units idle increases Fragmentation. Minimizing P reduces delay, smooths load, and discourages wasted GPU.
- Non-trivial: α,β chosen positive make the terms meaningful; they are not constant.

Choice rationale
- Variance-based imbalance targets any resource hot-spots across slots (CPU, RAM, GPU, Network). This aligns with operational goals to avoid overloaded windows and underutilised windows.
- Fragmentation specifically penalises unused GPU capacity because GPUs are expensive and fragmented allocation reduces throughput for GPU-bound tasks.
