# ARCH_ULTIME — experimental protocol and results

## 1. Scope

This evaluation compares the reconstructed ARCH_ULTIME model with a compact causal Transformer. It does not compare ARCH against large pretrained models and does not support general claims that one architecture family is superior.

Actual environment: Python 3.13.5, PyTorch 2.10.0+cpu, single-thread CPU, CUDA unavailable.

## 2. Data

The main corpus contains 1,113 unique chunks from six French-language sources:

| Split | Chunks |
|---|---:|
| Train | 878 |
| Validation | 109 |
| Internal test | 126 |
| Total | 1,113 |

Split policy: hash modulo 100 of `source_id|section`; train below 80, validation below 90, otherwise test. All chunks from one section of one source stay in the same split. Deduplication uses SHA-256 of exact normalized text.

Sources: corrected French ARCH 1.0, corrected French ARCH 2.0, `all_hl_modifier_corrige_FR.md`, the French ARCH_ULTIME proposal, and original ARCH 1.0/2.0 TeX. The three PDFs were text-extracted and hashed for audit; their text was not added a second time when already represented in TeX/Markdown.

**Data limitations:** small corpus, French-only model corpus, derived from supplied project documents. Similar content may remain across original/corrected source versions despite exact deduplication. No independent external OOD benchmark or general-purpose corpus was supplied.

## 3. Models and budget

| Setting | ARCH_ULTIME | Transformer baseline |
|---|---:|---:|
| Parameters | 109,901 | 107,755 |
| Relative gap | \multicolumn{2}{c}{1.9719%} |
| Vocabulary | 259 byte/control tokens | same |
| Context | 96 bytes | 96 bytes |
| Layers | 2 ARCH blocks | 1 single-head causal Transformer block |
| Optimizer | AdamW | AdamW |
| Updates | 1,700 | 1,700 |
| Seed | 20261222 | 20261222 |
| Batch schedule | 8 for steps 1–650, then 4 for steps 651–1700 | same |
| Hardware | CPU, 1 thread | same |

Checkpoints are atomically written every 10 updates; rolling snapshots are also written at designated milestones. `latest` and phase checkpoints include optimizer and RNG state for resumption.

The `best` checkpoint is selected using periodic CE on a deterministic validation subset (at most 16 documents, up to four context windows per document). Final report metrics are recomputed on the entire validation and test splits. Therefore `best_validation_ce_from_training` is not the same quantity as full-validation CE.

## 4. Pretraining results — full-split evaluation

| Measure | ARCH_ULTIME | Transformer |
|---|---:|---:|
| Parameters | 109,901 | 107,755 |
| Full validation CE | 2.28173698 | 2.59376956 |
| Validation perplexity | 9.79367308 | 13.38011384 |
| Validation bytes evaluated | 55,221 | 55,221 |
| Internal test CE | 2.27576698 | 2.59084972 |
| Internal test perplexity | 9.73538295 | 13.34110296 |
| Test bytes evaluated | 55,675 | 55,675 |

These are cross-entropy/perplexity values **per UTF-8 byte**, not BPE-token perplexities directly comparable to large LLM reports. ARCH has lower CE on this internal corpus; this does not prove external generalization.

## 5. CPU forward latency

Protocol: batch 1, sequence length 96 bytes, 5 warmups, 40 measured calls, single-thread CPU. This measures `forward` only, excluding tokenization and full autoregressive response generation.

| Measure | ARCH_ULTIME | Transformer |
|---|---:|---:|
| Median | 7.232 ms | 0.871 ms |
| P95 | 10.517 ms | 2.415 ms |
| P99 | 12.682 ms | 3.050 ms |
| Throughput for this forward | 13,274 bytes/s | 110,178 bytes/s |

Timing is sensitive to ambient CPU load and is not a multi-machine benchmark. In this environment, ARCH forward is slower than Transformer; at this small context size, sparse candidate selection does not offset projection and CordeDLia costs.

## 6. HLCTC / dense-fallback calibration

Thresholds were calibrated on validation only at checkpoint 1,700, using 53,042 confidence values and 53,042 margins. Selected thresholds:

- `route_low_threshold = 0.0854114145`
- `route_high_threshold = 0.6118408442`
- `ambiguity_margin = 0.0253373086`
- observed fallback fraction on the calibration sample: 0.0493571 (4.94%).

The policy targets about 5% fallback and less than 10% on that sample. This is not probability calibration and does not guarantee the same rate on other data.

## 7. Supervised prompt/answer fine-tuning

SFT contains 12 pairs extracted from sections 2–11 of the French proposal:

- P01–P08: 8 training pairs;
- P09–P10: 2 validation pairs;
- P11–P12: 2 test pairs.

Answers are source section bodies, extracted verbatim. Each model receives 300 additional updates; all network parameters are trained, not only LoRA matrices.

**Variant v1** (initial segmentation, 48 target bytes):

| Model | Answer-only validation CE before | After | Answer-only test CE before | After |
|---|---:|---:|---:|---:|
| ARCH_ULTIME | 2.4059 | 2.2579 | 2.3105 | 2.2932 |
| Transformer | 2.6581 | 2.5138 | 2.5432 | 2.5018 |

**Variant v2** (BOS, 96-byte context, 88-byte prefix/8-byte target):

| Model | Answer-only validation CE before | After | Answer-only test CE before | After |
|---|---:|---:|---:|---:|
| ARCH_ULTIME | 2.4147 | 2.2974 | 2.3157 | 2.2724 |
| Transformer | 2.6578 | 2.5435 | 2.5528 | 2.4937 |

ARCH keeps v1 as its default SFT checkpoint because its validation CE (2.2579) is better than v2 (2.2974). Test CE is not used for checkpoint selection. The SFT test set contains only two questions. These numbers show adaptation to a tiny source-derived task, not general QA ability. Both variants are included.

## 8. Inspection of actual generations

Twelve prompts P01–P12 were run without editing. Main files:

**SFT v1** (checkpoint metadata `best_*_sft.pt`):

- `reports/prompts/responses_arch_final_sft_300_v2.jsonl` and `.csv`;
- `reports/prompts/responses_baseline_final_sft_300_v2.jsonl` and `.csv`;
- `reports/prompts/generation_summary_final_sft_300_v2.json`;
- `reports/prompts/nucleus6_inference_audit_final_sft_300_v2.jsonl`.

**SFT v2** (checkpoint metadata `best_*_sft_v2.pt`):

- `reports/prompts/responses_arch_final_sft_v2_300.jsonl` and `.csv`;
- `reports/prompts/responses_baseline_final_sft_v2_300.jsonl` and `.csv`;
- `reports/prompts/generation_summary_final_sft_v2_300.json`;
- `reports/prompts/nucleus6_inference_audit_final_sft_v2_300.jsonl`.

Manual inspection of all 24 outputs confirms incoherent generation: lexical fragments, formula artifacts and no reliable answer to the question. No output was corrected, filtered to make results look better, or presented as a good answer. The neural model is therefore not classified as an operational conversational assistant.

A separate BM25 mode also processed the 12 prompts and returned up to three exact source passages per query:

- `reports/prompts/responses_grounded_final_v2.jsonl`;
- `reports/prompts/responses_grounded_final_v2.csv`;
- `reports/prompts/grounded_summary_final_v2.json`;
- `reports/prompts/nucleus6_grounded_audit_final_v2.jsonl`.

These passages include `source_id`, path, section and SHA-256. They are document retrieval, not neural generation and not a model score.

## 9. Software tests

`PYTHONPATH=src pytest -q tests` completes with **17 passing tests**. Coverage includes:

- view dimensions and HME causality;
- no future-position leakage;
- finite gradients, including zero-distance CordeDLia;
- CRC zero-denominator behavior;
- dense fallback and HLCTC routing;
- TT-SVD compression, error bound, exact fallback, ACL/TTL;
- NUCLEUS-6 allowlist, anti-replay, SHA-256 chain and tamper detection;
- end-to-end prompt response;
- BM25 retrieval and provenance;
- batch schedule boundaries.

These tests establish local software invariants, not cognitive quality or production security.

## 10. Conclusion

The experimental pipeline is trained, checkpointed, queryable and tested; comparison with a compact Transformer is documented. **The conversational-quality gate has not passed.** The next research steps should increase corpus quality and scale, use a subword tokenizer, enlarge context, obtain independent OOD data, run module ablations and evaluate responses with independent judges. It would be incorrect to present this reconstruction as a general assistant or as broad validation of ARCH_ULTIME.
