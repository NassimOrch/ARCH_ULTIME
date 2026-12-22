# ARCH_ULTIME — auditable experimental reconstruction

**Delivered version:** `0.2.0-reconstructed`  
**Build date:** 22 December 2026  
**Status:** end-to-end training and tests completed; neural generation quality is not sufficient for a reliable assistant.

## What this delivery contains

This is a **new reconstruction** of the formalized ARCH_ULTIME proposal from the supplied documents. It is not a bit-exact restoration of the ARCH_ULTIME checkpoints mentioned in the previous work register: those checkpoint bytes were not present in the filesystems accessible to this session. The nested ARCH 1.0 checkpoints were preserved as a separate reference and were never renamed or represented as ARCH_ULTIME.

The reconstruction includes:

- a byte-level autoregressive `ARCH_ULTIME` language model (109,901 parameters) implementing computable versions of the consolidated proposal's typed CHAR/ST/EMB/HME views, Super-Cords, CordeDLia dissimilarity, sparse Attention-Revers with causal dense fallback, CRC field, LoRA, MPS-ADN memory, HLCTC routing and NUCLEUS-6 audit;
- training from random initialization for 1,700 optimizer updates, followed by two independent 300-update SFT variants (v1 and v2) on answers extracted verbatim from ARCH source sections;
- a parameter-matched causal Transformer baseline (107,755 parameters), trained with the same data, seed, optimizer-update budget and context;
- neural-generation CLI, a BM25 source-retrieval CLI returning exact passages with provenance, 12 evaluation prompts and all raw outputs;
- source data, manifests, tests, bilingual reports, checkpoints, five backup snapshots and a path/action register.

## Critical limitation — read before use

The neural model runs end-to-end, but generations after pretraining and SFT remain mostly incoherent (word fragments, punctuation and formula fragments). **It must not be used as a reliable factual or conversational assistant.** Raw generations are not corrected or rewritten and are included for inspection.

For verifiable questions about the ARCH documents, use `grounded_chat.py`. This is BM25 document retrieval: it returns *verbatim* source passages with file, section and SHA-256 provenance. It is not neural text generation, and its results are not part of the language-model metrics.

## Quick start

Tested environment: Python 3.13.5, PyTorch 2.10.0+cpu, single-thread CPU. CUDA was not available during development.

```bash
cd implementation
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# ARCH_ULTIME SFT neural generation (experimental; limited quality)
PYTHONPATH=src python scripts/chat.py \
  --prompt "Explain the CRC field in ARCH_ULTIME." \
  --max-new-tokens 120

# Use pre-SFT weights
PYTHONPATH=src python scripts/chat.py \
  --prompt "Explain the CRC field in ARCH_ULTIME." \
  --base-only --max-new-tokens 120

# Verifiable source retrieval
PYTHONPATH=src python scripts/grounded_chat.py \
  --prompt "How does CRC handle a zero weight sum?" \
  --top-k 3

# Tests
PYTHONPATH=src pytest -q tests
```

Neural inference reads `configs/security_policy.json`. The `local` principal is allowed by default. NUCLEUS-6 adds in-process anti-replay and a SHA-256 hash chain; this is not strong authentication or production security.

## Training and reproduction

The main corpus is built by `scripts/build_corpus.py` from six French sources and split into 878 training, 109 validation and 126 test chunks. Splits are grouped by source section and deduplicated using SHA-256 of normalized text. PDFs were text-extracted for audit; their text was not added a second time because the same content is already represented in TeX/Markdown sources.

Both models were trained on CPU with seed `20261222`, 1,700 AdamW updates and a 96-byte context. The identical batch schedule is encoded in both configs: batch 8 through step 650, then batch 4 through step 1700. Base checkpoints are `implementation/artifacts/checkpoints/best_arch.pt` and `best_baseline.pt`.

Supervised fine-tuning uses 8 source-derived question/answer pairs for training, 2 for validation and 2 for test, for 300 updates per architecture and variant. Variant v1 uses the initial segmentation; variant v2 adds BOS and aligns prefix/target to the 96-byte context (88 prefix bytes and 8 target bytes). Weights are separate: `best_arch_sft.pt` / `best_baseline_sft.pt` (v1) and `best_arch_sft_v2.pt` / `best_baseline_sft_v2.pt` (v2). Validation-based selection keeps v1 as the ARCH default; v2 is preserved as a separate experiment. Target answers are source section bodies and are not rewritten.

To query v2 explicitly:

```bash
PYTHONPATH=src python scripts/chat.py \
  --prompt "Explain the CRC field in ARCH_ULTIME." \
  --sft-suffix v2 --max-new-tokens 120
```

Both variants still produce largely incoherent text. SFT v2 did not improve ARCH validation CE over v1 (2.2974 vs 2.2579). Neither variant is classified as a reliable assistant.

Resume an interrupted run in a working copy:

```bash
PYTHONPATH=src python scripts/train.py --model arch --target-step 1700 --resume
PYTHONPATH=src python scripts/train.py --model baseline --target-step 1700 --resume
PYTHONPATH=src python scripts/train_sft.py --model arch --target-step 300 --resume
PYTHONPATH=src python scripts/train_sft.py --model baseline --target-step 300 --resume
```

For a from-scratch run, use a clean copy: omitting `--resume` would replace existing `latest` and `best` files.

## Comparison results

Final full-split evaluation was recomputed from checkpoints. Best checkpoints were selected using a deterministic validation subset, never the test split.

| Measure | ARCH_ULTIME | Causal Transformer |
|---|---:|---:|
| Parameters | 109,901 | 107,755 |
| Parameter-count gap | 1.97% | matched |
| Full validation CE | 2.2817 | 2.5938 |
| Validation perplexity | 9.7937 | 13.3801 |
| Internal test CE | 2.2758 | 2.5908 |
| Internal test perplexity | 9.7354 | 13.3411 |
| Median CPU forward latency | 7.232 ms | 0.871 ms |
| CPU forward P95 | 10.517 ms | 2.415 ms |

Latency is a batch-1 forward pass over 96 bytes, 5 warmups and 40 measured repeats on one CPU thread. It is not full response-generation latency. ARCH is slower on this measurement. The corpus is small, internal and derived from the supplied documents; there is no external OOD benchmark. These results do not establish general superiority or conversational ability.

## Directory layout

- `sources/`: unchanged source archive, extracted texts/LaTeX and ARCH 1.0 reference release.
- `implementation/src/arch_ultime/`: model modules.
- `implementation/scripts/`: corpus construction, training, evaluation, prompt/response and chat scripts.
- `implementation/data/`: splits, manifests and SFT data.
- `implementation/artifacts/checkpoints/`: weights, phase states and rolling checkpoints.
- `implementation/reports/`: histories, metrics, calibration and raw responses.
- `implementation/docs/`: bilingual technical documentation and audits.
- `backups/`: five independent snapshot archives.
- `registry_snapshots/`: dated register copies.
- `release/`: final package, optional parts, verifier and reassembly script.

## Integrity, backups and reassembly

Five backup archives are provided under `backups/`; their scope and restoration procedures are documented in `BACKUP_INDEX.md`. The master path/action register is `REGISTRE_TRAVAIL.md`, with five separate snapshots under `registry_snapshots/`.

After extracting the package, run `python release/verify_release.py --skip-tests` to check checksums, source manifests, nested ZIPs, all five TAR archives, all 62 checkpoints through strict PyTorch loading, training summaries, prompt outputs and NUCLEUS-6 audit chains. Then run separately `cd implementation && PYTHONPATH=src python -m pytest -q tests` and `python -m compileall -q src scripts tests`. These three separate commands were verified from the cleanly extracted package on the delivery CPU runtime. Instructions for reassembling split volumes are in `release/REASSEMBLY_INSTRUCTIONS_FR_EN.md`.

## Additional documentation

- `implementation/docs/ARCHITECTURE_EN.md`: formalism and source/code mapping.
- `implementation/docs/EVALUATION_EN.md`: protocol, results and interpretation.
- `implementation/docs/GAPS_AND_LIMITATIONS_EN.md`: explicit gaps and limitations.
- French equivalents: files ending in `_FR.md`.
- Recovery/rebuild audit: `implementation/docs/RECOVERY_AND_REBUILD_AUDIT_FR_EN.md`.
- Backup index: `BACKUP_INDEX.md`.
