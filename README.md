



# ARCH_ULTME
ARCH_ULTME

# ARCH_ULTIME — Global Project and Delivery Guide

**Edition:** `0.2.0-reconstructed`  
**Delivery reviewed:** 22 December 2026  
**Declared author / rights holder of original ARCH materials:** Bensalem Nassim  
**Status:** experimental reconstruction, trained and tested; neural generation remains unreliable.

> **Read first.** This package contains an experimental ARCH_ULTIME implementation, not a production-ready conversational assistant. Neural outputs are often incoherent. To inspect the ARCH documents with traceable excerpts, use the BM25 document-retrieval mode described below.

## 1. What is ARCH_ULTIME?

ARCH_ULTIME is a proposed language-model architecture and a research implementation reconstructed from the supplied ARCH documents. The delivered implementation is a small byte-level autoregressive model with **109,901 parameters**. It implements computational and testable versions of several proposed mechanisms:

- typed CHAR/ST/EMB/HME representations and dynamic DToken composition;
- Super-String states and CordeDLia dissimilarity;
- sparse Attention-Revers, with a dense causal fallback where required;
- CRC field and associated numerical safeguards;
- LoRA adapters;
- MPS-ADN latent memory/projections;
- HLCTC routing/control;
- NUCLEUS-6 local orchestration and traces.

These names describe mechanisms present in this reconstruction. They do not mean that every theoretical hypothesis in the source documents has been fully implemented, scientifically validated, or demonstrated at scale. The proposal-to-code mapping is documented in `implementation/docs/ARCHITECTURE_FR.md`.

### Reconstruction, not historical restoration

Version `0.2.0-reconstructed` was rebuilt from the accessible documentary sources. It is **not a bit-exact restoration** of earlier ARCH_ULTIME weights. The ARCH 1.0 checkpoints found in the nested reference are kept as a separate historical baseline; they have not been renamed or represented as ARCH_ULTIME weights.

## 2. Package contents

The root ZIP contains `ARCH_ULTIME_PERMANENT/` and the following items:

| Path | Contents / purpose |
|---|---|
| `README_GLOBAL_FR.md`, `README_GLOBAL_EN.md` | Complete global guides in French and English |
| `README_FR.md`, `README_EN.md` | FR/EN getting-started guides and main results |
| `LICENCE_ARCH_ULTIME.md` | Proposed license for only the ARCH_ULTIME materials expressly covered by it |
| `REGISTRE_TRAVAIL.md` | Operation, path, decision and result log |
| `registry_snapshots/` | Registry backups at project milestones |
| `BACKUP_INDEX.md` | TAR snapshot inventory and restoration instructions |
| `sources/ARCHIVE_ORIGINALE_LIVRAISON.zip` | Original user-supplied archive retained as provenance source, if present in the edition |
| `sources/extracted/` | Extracted source documents and text, if present in the edition |
| `sources/baseline_arch_1_0/` | Separate ARCH 1.0 + ACCE reference material |
| `implementation/src/arch_ultime/` | Python model, attention, string, memory, tokenizer, governance, orchestration and retrieval modules |
| `implementation/configs/` | ARCH, Transformer baseline and local security-policy configurations |
| `implementation/scripts/` | Corpus, training, SFT, evaluation, generation, chat and document-retrieval scripts |
| `implementation/data/` | Corpus, train/validation/test splits, manifests and SFT datasets |
| `implementation/artifacts/checkpoints/` | ARCH and Transformer checkpoints, SFT v1/v2 weights, phase and rolling backups |
| `implementation/reports/` | Comparisons, histories, metrics, logs and prompt/response outputs |
| `implementation/docs/` | Architecture, evaluation, limitations, provenance and reconstruction audit (FR/EN) |
| `implementation/tests/` | Unit tests, inference, retrieval and training-schedule tests |
| `backups/` | TAR snapshots; check the received edition against `BACKUP_INDEX.md` and checksums |
| `release/` | ZIP manifest, split volumes, reassembly script and bilingual instructions |
| `CHECKSUMS.sha256` | SHA-256 hashes for delivery files |

### Prompts and responses

Raw evaluation questions and outputs are stored under `implementation/reports/prompts/`:

- `prompts.jsonl`: the 12 evaluation prompts;
- `responses_arch_final_sft_300.jsonl` and `.csv`: ARCH outputs after SFT v1;
- `responses_baseline_final_sft_300.jsonl` and `.csv`: Transformer outputs after SFT v1;
- `responses_arch_final_sft_v2_300.jsonl` and `.csv`: ARCH outputs after SFT v2;
- `responses_baseline_final_sft_v2_300.jsonl` and `.csv`: Transformer outputs after SFT v2;
- additional `*_v2` or `*_sft_v2_*` files: alternative exports retained for audit/replay; do not treat them as a separate independent model.

JSONL is preferred for structured processing; CSV is convenient for spreadsheets. Responses are retained raw and have not been editorially corrected.

## 3. Software architecture

The package separates four layers:

1. **Neural model** — byte-level tokenizer, embeddings, processing blocks, ARCH mechanisms and causal prediction head.
2. **Training and evaluation** — corpus and splits, base training, SFT, checkpoints, cross-entropy/perplexity and latency measurements.
3. **Querying** — neural generation (`chat.py`) and sourced document retrieval (`grounded_chat.py`), which are distinct modes.
4. **Local governance and audit** — input validation, configured local authorization, replay protection and NUCLEUS-6 hash chain. These controls are not strong authentication or a security certification.

## 4. Installation and use

### Environment

The tested reference environment was Python 3.13.5, PyTorch 2.10.0+cpu, single-thread CPU. CUDA was unavailable during the build. Other versions or GPUs may require adjustments and revalidation.

From the `implementation/` directory:

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Neural generation

```bash
# ARCH_ULTIME checkpoint selected by validation (SFT v1)
PYTHONPATH=src python scripts/chat.py \
  --prompt "Explain the CRC field in ARCH_ULTIME." \
  --max-new-tokens 120

# Model before SFT
PYTHONPATH=src python scripts/chat.py \
  --prompt "Explain the CRC field in ARCH_ULTIME." \
  --base-only --max-new-tokens 120

# Explicit SFT v2 variant
PYTHONPATH=src python scripts/chat.py \
  --prompt "Explain the CRC field in ARCH_ULTIME." \
  --sft-suffix v2 --max-new-tokens 120
```

**Caution:** these commands demonstrate that the model runs; they do not guarantee correct answers. Do not use outputs as advice, automated decisions or factual answers without independent human validation.

### Sourced document retrieval

```bash
PYTHONPATH=src python scripts/grounded_chat.py \
  --prompt "How does CRC handle a zero sum of weights?" \
  --top-k 3
```

This mode performs BM25 retrieval over indexed fragments and returns text excerpts with file, section and hash. It **does not generate** these answers with the neural network. Replay the document-query batch with:

```bash
PYTHONPATH=src python scripts/run_grounded_prompts.py
```

### Tests and compilation

From `implementation/`:

```bash
PYTHONPATH=src python -m pytest -q tests
python -m compileall -q src scripts tests
```

The delivered suite passed 18 tests in the environment described by the reports. Rerun the checks in every new environment.

## 5. Training and variants

### Base training

The reconstructed corpus contains 1,113 unique segments: 878 train, 109 validation and 126 test. Data comes from the supplied ARCH documents; this is a specialized internal corpus, not a general-purpose corpus. ARCH and the causal Transformer were trained from initialization with seed `20261222`, 1,700 AdamW updates and a 96-byte context. Batch size was 8 through step 650 and 4 through step 1,700.

### Supervised fine-tuning (SFT)

The SFT set contains 12 question/answer pairs: 8 train, 2 validation and 2 test. Each architecture received 300 updates for each protocol:

- **SFT v1:** initial segmentation; checkpoints `best_arch_sft.pt` and `best_baseline_sft.pt`;
- **SFT v1 replay:** deterministic replay of v1, stored with suffix `v1_replay`; final tensor hashes were compared with the original v1 weights;
- **SFT v2:** added BOS token and aligned prefix/target within the 96-byte context; checkpoints `best_arch_sft_v2.pt` and `best_baseline_sft_v2.pt`.

`best_*` checkpoints are selected according to the validation criterion in the reports. `latest_*` and `sft_phase_*` files support resumption and audit; they are not all distinct final models. Do not overwrite or mix the `v1`, `v1_replay` and `v2` suffixes.

Resume training in a working copy:

```bash
PYTHONPATH=src python scripts/train.py --model arch --target-step 1700 --resume
PYTHONPATH=src python scripts/train.py --model baseline --target-step 1700 --resume
PYTHONPATH=src python scripts/train_sft.py --model arch --target-step 300 --resume
PYTHONPATH=src python scripts/train_sft.py --model baseline --target-step 300 --resume
```

To start from scratch, use a clean copy: without `--resume`, `latest` and `best` files may be replaced.

## 6. Results and interpretation

### Base models

| Metric | ARCH_ULTIME | Causal Transformer |
|---|---:|---:|
| Parameters | 109,901 | 107,755 |
| Full validation CE | **2.2817** | 2.5938 |
| Validation perplexity | **9.7937** | 13.3801 |
| Internal test CE | **2.2758** | 2.5908 |
| Internal test perplexity | **9.7354** | 13.3411 |
| Median CPU forward latency | 7.232 ms | **0.871 ms** |
| P95 CPU forward latency | 10.517 ms | **2.415 ms** |

### SFT v1 and v2 (response-only CE)

| Variant | Architecture | Validation CE | Internal test CE |
|---|---|---:|---:|
| SFT v1 | ARCH | **2.2579** | 2.2932 |
| SFT v1 | Transformer | 2.5138 | 2.5018 |
| SFT v2 | ARCH | 2.2974 | **2.2724** |
| SFT v2 | Transformer | 2.5435 | 2.4937 |

ARCH has lower CE than the baseline on this particular dataset, but is slower in CPU forward passes. ARCH SFT v1 has the best validation CE; ARCH SFT v2 has a slightly lower test CE. The test split contains only two questions and is derived from the source documents, so these figures do not establish general superiority. Generated responses remain incoherent despite the measured losses.

Latency measures batch-1 forward passes over 96 bytes, with 5 warmups and 40 repetitions on a single-thread CPU; it is not full text-generation latency. No independent out-of-distribution benchmark is provided.

## 7. Integrity, audit and reassembly

The delivery ZIP is split into four volumes. Place all four parts and the manifest in the same directory, then run:

```bash
python reassemble_release.py
```

The script checks each part's size and SHA-256, reconstructs the ZIP, verifies the global hash and checks ZIP CRC. The published hash for the reviewed archive is:

`58300af2b689609ee2f81aabcced21a3506940c4ab22b2357f805f9566a243fc`

After extraction, verify `CHECKSUMS.sha256`, source manifests, nested archives and checkpoints. `implementation/docs/RECOVERY_AND_REBUILD_AUDIT_FR_EN.md` describes the checks actually run. TAR backups and registry snapshots are recovery copies; their presence may vary by distributed edition, so compare the actual file list with `BACKUP_INDEX.md` and checksums before assuming a snapshot is complete.

## 8. Three repositories and their licenses — mandatory separation

The project has three separate licensing perimeters. The parent ARCH_ULTIME repository does not merge their rights and does not replace the license files belonging to each repository.

| Repository | Expected license file at repository root | Boundary rule |
|---|---|---|
| `ARCH_1_0` | `LICENCE_ARCH_1.0.md` | Read and apply this license to every ARCH 1.0 file, code, weight, document or derivative. Refer to the ARCH_1_0 repository and its original documentation. |
| `ARCH_1_0_ACCE` | `LICENCE_ARCH_1_0_ACCE.md` | Read and apply this license to the integrated ARCH 1.0 + ACCE package and covered ACCE components. Refer to the ARCH_1_0_ACCE repository and its original documentation. |
| `ARCH_ULTIME` | `LICENCE_ARCH_ULTIME.md` | This license covers only ARCH_ULTIME materials expressly identified as covered and for which the licensor holds the necessary rights. |

**No license migrates between repositories.** Inclusion, mirroring, vendoring, submoduling, copying, extracting or repackaging a file does not move it under `LICENCE_ARCH_ULTIME.md`. Removing a file from ARCH_1_0_ACCE does not automatically make it subject to the ARCH_1_0 or ARCH_ULTIME license either.

**Recovery rule for material found inside ARCH_ULTIME:**

1. Identify the file and its originating repository using its path, manifest and notices.
2. Read the originating repository's license before copying, extracting, executing, modifying, training, redistributing or publishing a derivative.
3. If a file combines ARCH 1.0 and ACCE, or its provenance cannot reliably separate the components, treat it as belonging to the combined ARCH_1_0_ACCE perimeter until the rights holders provide written clarification.
4. If the file or its upstream license is missing, ambiguous or incomplete, do not assume permission exists. Pause the affected operation and obtain the governing text or written authorization.
5. Preserve license files, copyright notices, notices, manifests, attributions and hashes with every redistributed copy.

**Verification limitation for this edition:** the filenames above are the expected names supplied for the three repositories. The two upstream license files for ARCH 1.0 and ARCH 1.0 + ACCE were not present in the source archive examined; their detailed clauses could not therefore be verified here. No statement in this guide about their revenue thresholds, research permissions, mandatory signatures, derivatives or termination should be treated as a certified summary of those texts. The ARCH 1.0 + ACCE reference included in the archive is retained as provenance material, not as permission to reuse it.

The ARCH_ULTIME license is a custom **source-available** license with conditional commercial authorization. It is not OSI-approved and must not be described as “Open Source” under the OSI definition. That classification does not, by itself, mean that the license is legally void: validity, interpretation and enforceability depend on applicable law and the rights actually held by the licensor. Obtain legal review before publication or commercial exploitation.

## 9. Further reading

- `implementation/docs/ARCHITECTURE_FR.md` — architecture and proposal/code mapping;
- `implementation/docs/EVALUATION_FR.md` — protocol, tables and interpretation;
- `implementation/docs/LIMITES_ET_DECISIONS_FR.md` — limitations and reconstruction decisions;
- `implementation/docs/SOURCES_AND_PROVENANCE_FR_EN.md` — source provenance;
- `implementation/docs/RECOVERY_AND_REBUILD_AUDIT_FR_EN.md` — integrity and reconstruction audit;
- `BACKUP_INDEX.md` and `REGISTRE_TRAVAIL.md` — backups and operation log;
- `LICENCE_ARCH_ULTIME.md` — terms for covered ARCH_ULTIME materials only;
- `LICENCE_AUDIT_FR_EN.md` — license-boundary review and verification limitations.

---

**General disclaimer:** technical and legal documentation is provided for information only. Users must verify applicable rights, third-party dependencies, data permissions and compliance for their own use. The license provides no guarantee of performance, security or non-infringement.
