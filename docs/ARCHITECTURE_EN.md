# ARCH_ULTIME — formalization and code mapping

## 1. Scientific status and traceability rule

The source `sources/extracted/ARCH_ultimate_model_EN.md` (and French counterpart) identifies ARCH_ULTIME as a **consolidated technical/research proposal, not an experimentally validated result**. It explicitly treats cords, tension, resonance and semantic gravity as computable algorithmic abstractions rather than established physical phenomena. It does not demonstrate AGI, general Transformer superiority or quantum advantage.

This document separates:

- **Source requirement:** a mechanism explicitly stated in the consolidated proposal or corrected source documents.
- **Implementation choice:** a concrete numerical form chosen to make the mechanism executable and testable.
- **Gap/extension:** a property not implemented, or an addition that must not be attributed to the source formalism.

Paths below are relative to `implementation/` unless otherwise stated.

## 2. Typed representation — CHAR, ST, EMB, HME

### Source contract

For token/item `i`, the proposal retains four distinct views:

\[
x_i=(x_i^{char},x_i^{st},x_i^{emb},x_i^{hme}),\qquad
z_i=\sum_q M_{i,q}P_qx_i^{(q)}.
\]

Fusion is allowed only after projection to a shared dimension and application of a modality mask. Unaligned views must not be added directly.

### Implementation

In `src/arch_ultime/model.py::TypedEmbedding`:

| View | Concrete computation | Intermediate width |
|---|---|---:|
| CHAR | Byte-ID embedding (259-token vocabulary), linear projection | 24 → 48 |
| ST | Deterministic category among six byte types (letter/non-ASCII, whitespace, digit, punctuation, control, special), embedding and projection | 12 → 48 |
| EMB | Learned byte-token embedding and projection | 24 → 48 |
| HME | Two causal convolutions with kernels 3 and 7 over EMB, left-only padding | 48 → 48 |

The views are stacked and mask-averaged. `view_mask` accepts shape `[batch, time, 4]`; all four text-derived views are active by default.

### Limitations

- All four views derive from the **same byte-level text stream**. There is no genuine image, audio, video or sensor encoder. The proposal's multimodality is not implemented.
- Masks are implemented, but detection of truly absent modalities is not connected to a multimodal input pipeline.
- Dynamic DToken level promotion/degradation is not implemented; `ST` represents byte categories, while HLCTC routes on a confidence score.
- The tokenizer is lossless UTF-8 byte-level (256 byte values + PAD/BOS/EOS = 259 IDs), not BPE/SentencePiece. The configured context is 96 bytes, not 96 words.

## 3. Super-Cords

### Source contract

The source state is:

\[
CS_i=(p_i,\tau_i,\chi_i,\theta_i,c_i,z_i,t_i),
\]

representing latent position, tension/activation, signature, heat/priority, confidence, latent content and temporal metadata.

### Implementation

In `src/arch_ultime/cord.py::SuperCordEncoder`:

- `position`: linear projection to 16 dimensions;
- `tension`: scalar linear projection with `tanh`;
- `signature`: 16D projection followed by L2 normalization;
- `heat`: scalar projection with `sigmoid`;
- `confidence`: scalar projection with `sigmoid`;
- `latent`: copy of the input vector (`d_model` dimensions);
- `time_index`: normalized sequence position in `[0,1]` (zero for singleton sequences).

Confidence is a **routing score**; the HLCTC threshold calibration below does not make it a statistically calibrated probability.

## 4. CordeDLia — dissimilarity, not a proven metric

### Source contract

The proposal combines position, tension difference, signature dissimilarity and heat difference with non-negative weights:

\[
d_C(i,j)=\alpha\widetilde{\|p_i-p_j\|}
+\beta\widetilde{|\tau_i-\tau_j|}
+\delta(1-\operatorname{Sim}(\chi_i,\chi_j))
+\lambda(1-\operatorname{Sim}(\theta_i,\theta_j)).
\]

Without proof of metric axioms (strict positivity, symmetry, triangle inequality), the output must be called a dissimilarity score.

### Implementation

`src/arch_ultime/cord.py::CordeDLia`:

1. Learns four `softplus` weights, hence non-negative.
2. Normalizes them to sum to one.
3. Smooths the position norm with `sqrt(sum(diff²)+1e-8)` for a finite derivative at zero distance.
4. Bounds the position component with `r/(1+r)`.
5. Uses absolute tension difference, `1-cos(signature)` and absolute heat difference.
6. Clamps the final score to `[0,2]`.

The same component family penalizes candidate scores in Attention-Revers. Weights are learned with the model and frozen in the selected checkpoint.

**No guarantee:** CordeDLia is not certified as a mathematical metric.

## 5. Attention-Revers

### Source contract

The proposal recommends candidate selection (`TopK`), weighted aggregation and fallback to exact/partial attention when confidence is low, scores are ambiguous or an OOD signal requires it. It does not claim classical attention is useless.

### Implementation

`src/arch_ultime/attention.py::AttentionRevers`:

- LoRA Q/K/V/output projections;
- content score `q·k/√d`;
- subtracts a penalty proportional to CordeDLia dissimilarity;
- causal rolling candidate window `W=24`;
- `top_k=6` selection;
- softmax weighted aggregation over selected values;
- exact causal dense fallback for query rows where HLCTC level is 2 (confidence below the low threshold) or top-1/top-2 margin is below the ambiguity threshold.

The sparse path has dominant approximate cost `O(B·T·W·d)` plus TopK work. If `R` query positions fall back, dense fallback adds about `O(R·T·d)`. If many positions fall back, sparsity gains shrink.

### Limitations

- No independent OOD detector is implemented; only confidence and score margin trigger fallback.
- Fallback computes attention over the full available causal prefix, not only the local window.
- Final thresholds were calibrated on a validation sample at step 1,700; the measured fallback fraction on that sample is 4.94%. This is not a guarantee under distribution shift.

## 6. CRC — contextual resonance field

`src/arch_ultime/attention.py::CRCField` performs a causal cumulative aggregation over already-attended representations:

\[
F_t=\begin{cases}
\frac{\sum_{i\le t}c_i a_i}{\sum_{i\le t}c_i},&\sum_{i\le t}c_i>10^{-8},\\
0,&\text{otherwise.}
\end{cases}
\]

The field is multiplied by a learned scalar gate (`sigmoid(gate)`) and added to the attended state. A zero denominator explicitly disables the field; epsilon protects division but does not itself define the zero case.

This is a concrete causal normalized implementation, not an exhaustive implementation of arbitrary two-index sums across all layers and modalities. The source's entropy-confidence calculation is not exposed as a separate output in this prototype.

## 7. LoRA and training

`LoRALinear` uses:

\[
W'=W+\frac{\alpha}{r}BA.
\]

The model rank is `r=2`; LoRA layer default alpha is `8`. Q/K/V/output and ARCH MLP projections are adapted.

`set_lora_only_trainable()` can freeze base weights and train only `lora_A`/`lora_B`, but **it was not enabled for the delivered runs**. Pretraining and SFT optimized all network parameters. LoRA exists as an additive branch, but this experiment is not LoRA-only fine-tuning.

## 8. ADN_emb and MPS-ADN

`src/arch_ultime/memory.py` provides a classical Tensor-Train / Matrix Product State codec (TT-SVD):

- pads to a power-of-two length;
- performs sequential SVD decomposition, configurable maximum rank (`8` by default);
- measures relative reconstruction error;
- restores exact raw FP32 if error exceeds tolerance;
- stores shape, checksum, version, ACL principal and TTL metadata;
- uses a bounded FIFO cache.

This is a classical tensor-decomposition algorithm, not quantum computation; no quantum advantage is claimed.

**Integration gap:** the codec and cache are implemented/tested, but they are not an attention K/V cache integrated into every layer. In `ARCH_N`, the cache stores generated output in deterministic mode (`temperature <= 0`). The default sampling mode does not use it. The proposal's K/V/ADN_emb storage is therefore only partially realized.

## 9. ARCH_S, ARCH_N and HLCTC

- `ARCH_S` is the specialized network: `TypedEmbedding`, ARCH blocks, attention, MLP and prediction head.
- `ARCH_N` is the orchestration wrapper: NUCLEUS-6 authorization, byte tokenization, generation, deterministic cache, routing-level selection and audit.
- `HLCTC` maps confidence to deterministic levels 0/1/2 using two versioned thresholds. Level 2 triggers dense fallback in Attention-Revers.

**Limitation:** ARCH_N does not yet implement cognitive planning, multi-expert dispatch or complex hierarchical orchestration. HLCTC does not route between separate specialized models; it mainly controls processing levels and fallback.

## 10. NUCLEUS-6 — local governance

`src/arch_ultime/governance.py::NUCLEUS6`:

- checks an explicit principal allowlist loaded from `configs/security_policy.json`;
- rejects unauthorized principals and empty/replayed IDs;
- requires prior authorization before recording an event;
- links audit records by SHA-256 to the previous hash;
- verifies the chain on restart and detects tampering and duplicate IDs;
- calls `flush` and `fsync` after append.

**Important security limitation:** the supplied policy is a local demonstration allowlist (`local`, `evaluation`). There is no cryptographic identity authentication, HMAC/Ed25519 signature, central secret management or OS hardening of the log. NUCLEUS-6 is not a production identity system.

## 11. Separate document-retrieval extension

`src/arch_ultime/retrieval.py` adds a deterministic BM25 index over source chunks. `grounded_chat.py` and `run_grounded_prompts.py` return exact text plus source path, section and segment hash. This is explicitly a **document-retrieval extension**, not part of the source-defined neural score and not text generated by the model. It exists because raw neural generations remain incoherent; it does not conceal them.

## 12. Implemented inference pipeline

1. NUCLEUS-6 checks principal and replay policy.
2. UTF-8 prompt becomes byte IDs plus BOS.
3. `ARCH_S` computes CHAR/ST/EMB/HME and projected fusion.
4. Each block computes Super-Cord state.
5. CordeDLia adjusts candidate scores.
6. Attention-Revers selects causal top-k candidates.
7. HLCTC/margin selects exact dense fallback for uncertain positions.
8. CRC adds its causal aggregate if the denominator is nonzero.
9. The network predicts the next byte; decoding applies temperature/top-p/repetition penalty.
10. ARCH_N records prompt/response hashes, route and cache decision.

The retrieval mode uses a separate path: BM25 → verbatim excerpts → provenance metadata → NUCLEUS-6. It does not pass through the neural generation head.

## 13. Main source references

- `sources/extracted/ARCH_ultimate_model_EN.md` — consolidated proposal, sections 1–11.
- `sources/extracted/ARCH_modele_ultime_FR.md` — French version.
- `sources/extracted/Arch_1_0_corrige_FR.tex` and `Arch_2_0_corrige_FR.tex` — corrected TeX sources.
- `sources/extracted/all_hl_modifier_corrige_FR.md` — revised HL document.
- `sources/extracted/originaux/Arch_1_0.tex` and `Arch_2_0.tex` — originals.
- `sources/extracted/SHA256_MANIFEST.txt` — user archive manifest.

Implementation choices above must not be read as additional equations attributed to the proposal's author.
