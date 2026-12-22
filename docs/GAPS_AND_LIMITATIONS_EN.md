# ARCH_ULTIME — gaps, limitations and formalized decisions

## 1. General rule

A mechanism is not considered implemented merely because it appears in a description. This document separates the delivered reconstruction, engineering decisions and remaining work. Delivered weights belong to the 2026-12-22 reconstruction, not to the historical checkpoint bytes declared in register entries R-0111 through R-0135.

## 2. Gap matrix

| Source topic | Delivered state | Remaining choice/gap | Impact and next validation |
|---|---|---|---|
| DToken and four views | CHAR/ST/EMB/HME computed and projected | All views derive from byte text; dynamic DToken promotion/degradation is absent | Add true modality encoders and test masks with missing modalities |
| Super-Cords | Position, tension, signature, heat, confidence, latent state and normalized time | `t_i` is local normalized sequence position, not an external clock | Define multi-source time semantics if temporal data is supplied |
| CordeDLia | Bounded four-component score, positive normalized learned weights | Metric axioms are not proven; “distance” remains a dissimilarity | Test symmetry, bounds, robustness and ablation value; do not call it a metric |
| Attention-Revers | causal top-k within W=24, exact causal-prefix fallback | No OOD detector; fallback uses confidence/margin only | Add an independent OOD evaluator and measure fallback under shift |
| CRC | causal cumulative confidence-weighted aggregation, zero field when Z=0 | Specific causal variant; no separate entropy-confidence output | Compare CRC variants/ablations; define token/layer/modality normalization scope |
| ADN_emb / MPS-ADN | TT-SVD, relative-error measure, FP32 fallback, checksum/ACL/TTL/FIFO | No integrated attention K/V cache; ARCH_N cache applies only to deterministic outputs | Integrate K/V and measure compression/reconstruction/cache hit/miss cost |
| LoRA | low-rank branches on attention/MLP projections | All base parameters were trained; LoRA-only utility was not used | Run a separate LoRA-only experiment and compare trainable parameter counts |
| ARCH_S | stack of neural blocks implementing views, attention and MLP | One specialized network; no multi-expert router | Add separate experts only if ablations demonstrate gains |
| ARCH_N | authorization/tokenization/generation/deterministic cache/audit wrapper | No cognitive planning or expert orchestration | Define separate tasks and interfaces before expanding its cognitive role |
| HLCTC | deterministic 0/1/2 routing with validation-calibrated thresholds | Does not route across multiple models; score is not probabilistic | Reevaluate under OOD and after any checkpoint change |
| NUCLEUS-6 | local allowlist, anti-replay, SHA-256 chain, fsync and tamper detection | No authenticated identity, signature or external secret store | Integrate an identity/key provider and protect logs in real deployment |
| Multimodality | no image/audio/video encoder | current four views are text-derived only | Cannot be fulfilled without corresponding data and modality encoders |
| Neural interrogation | complete CLI and raw generation | generated answers remain incoherent after 1,700 + 300 updates | Quality gate not met; expand data/tokenizer/context and use human evaluation |
| Document retrieval | BM25 over six sources with exact passage return | Separate extension; does not generate answers or replace the network | Measure recall@k / MRR on annotated questions and keep separate from LM metrics |
| Generalization | internal train/validation/test splits | no external OOD set; small corpus and similar original/corrected versions | Build an independent test from sources not present in the archive |

## 3. Important quantitative limits

- 1,113 main chunks: 878 train, 109 validation and 126 test.
- Only 12 SFT examples: 8 train, 2 validation and 2 test.
- Two SFT segmentations were trained (v1 and v2, 300 updates each); v1 remains the default ARCH checkpoint because its validation CE is lower. Both v1/v2 neural generations remain incoherent.
- 96-byte context; severely limited for natural language.
- Byte-level tokenizer; CE/perplexity is calculated per UTF-8 byte.
- The generator does not produce reliable answers; all 24 final ARCH/Transformer outputs are preserved raw.
- ARCH is about 8.3× slower than Transformer at median CPU forward latency in the measured protocol (one protocol; full generation latency was not measured).
- Routing thresholds target about 5% fallback on a validation sample; no OOD stability guarantee.

## 4. Why retrieval is separate

A BM25 answer is a document excerpt, not text authored by the neural network. Presenting it as neural generation would be misattribution. Therefore it has a separate name, interface, audit log and evaluation files. Poor neural generations remain preserved and visible.

## 5. Criteria before stronger claims

1. Much larger corpus separated from ARCH design documents.
2. Subword tokenizer, longer context and documented training budget.
3. Generation evaluation on independent questions, factual accuracy, hallucination rate and human judges.
4. OOD tests and module-by-module ablations (CHAR/ST/EMB/HME, CordeDLia, Attention-Revers, CRC, MPS-ADN, LoRA, HLCTC).
5. Repeated latency/memory comparisons with matched parameters, hardware, tokenizer and budget.
6. External security audit if NUCLEUS-6 is expected to protect real users or data.

## 6. Final statement

This delivery is complete as an **experimental trained prototype with inference code, document retrieval, tests and traces**. It is not complete as a production-quality conversational assistant, a full multimodal implementation, or a scientific validation of all ARCH_ULTIME hypotheses. These limits are measured or explicitly identified rather than hidden.
