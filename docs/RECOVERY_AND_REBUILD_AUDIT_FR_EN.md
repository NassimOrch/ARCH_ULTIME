# Audit forensique de récupération ARCH_ULTIME — 22 décembre 2026

## Résultat exécutif

**Les fichiers binaires du modèle ARCH_ULTIME mentionnés dans le registre ne sont pas présents dans les systèmes de fichiers accessibles à cette session.** Cette conclusion porte sur les montages et archives inspectés ici ; elle ne prouve pas que les fichiers n’ont jamais existé ni qu’une copie externe détenue par l’utilisateur n’existe pas. Le registre reste une preuve d’une déclaration d’enregistrement et des chemins attendus, mais il ne contient pas les octets des poids et ne permet donc pas, à lui seul, de les reconstruire bit à bit.

## Périmètre de recherche

- Recherche de fichiers de modèle/checkpoint (`.pt`, `.pth`, `.ckpt`, `.safetensors`) et des noms `ARCH_ULTIME` dans `/mnt`, `/tmp`, `/home`, `/root`, puis sur le système de fichiers local accessible.
- Inspection récursive de `/mnt/data`, du chemin historique `/mnt/data/ARCH_ULTIME_WORK/`, du répertoire de récupération `/mnt/data/ARCH_ULTIME_RECOVERY/` et des planches de rendu visibles sous le répertoire de staging.
- Inspection indépendante du noyau Python : noyau neuf, sans variables ni objets de modèle conservés depuis l’exécution précédente.
- Inspection de l’archive utilisateur et de l’archive imbriquée ARCH 1.0, y compris leur intégrité ZIP et leur liste de membres.

## Vérification des chemins ARCH_ULTIME déclarés

| Chemin | Présence actuelle |
|---|---:|
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/checkpoints/candidate_110_steps_best.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/checkpoints/candidate_110_steps_phase_1.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/checkpoints/candidate_110_steps_phase_2.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/checkpoints/candidate_110_steps_phase_3.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/candidate_110_steps_baseline_transformer.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/checkpoints/candidate_1700_phase_1.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/checkpoints/latest.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/baseline_latest.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/checkpoints/phase_1.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/checkpoints/phase_2.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/checkpoints/phase_3.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/checkpoints/best.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/implementation/artifacts/baseline_transformer.pt` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_WORK/` | **ABSENT** |
| `/mnt/data/ARCH_ULTIME_RECOVERY/implementation/` (fichiers) | **0 fichier** |
| `/mnt/data/ARCH_ULTIME_RECOVERY/implementation/artifacts/checkpoints/` (fichiers) | **0 fichier** |

Les entrées R-0111 à R-0135 du registre portent les états « Réalisé » pour des chemins sous `/mnt/data/ARCH_ULTIME_WORK/implementation/`. Ces chemins ne sont cependant pas montés dans l’environnement courant. L’état historique du registre n’est donc pas traité comme vérification matérielle actuelle.

## Archives source

- Archive utilisateur : `/mnt/data/Livraison_ARCH_Bensalem_Nassim(1).zip` — 18763761 octets ; ZIP test : `PASS` ; 28 entrées ; aucun checkpoint binaire dans le ZIP externe.
- Archive imbriquée : `/mnt/data/ARCH_ULTIME_RECOVERY/sources/user_archive/ARCH_1_0_ACCE_RELEASE.zip` — 13655316 octets ; ZIP test : `PASS` ; 292 entrées ; contient les artefacts binaires de la release ARCH 1.0, pas de fichier nommé ARCH_ULTIME/ARCH_ULTIMATE.

## Checkpoints retrouvés — ARCH 1.0 uniquement

Les douze fichiers suivants appartiennent au répertoire `ARCH_1_0_ACCE_RELEASE/artifacts/`. Ils ont chacun été chargés avec `torch.load(..., weights_only=True)` dans PyTorch 2.10.0+cpu : 12/12 PASS. Ils constituent les poids de référence ARCH 1.0/ACCE ; ils ne sont pas substituables aux poids ARCH_ULTIME.

| Fichier relatif à la release ARCH 1.0 | Octets | SHA-256 | Chargement |
|---|---:|---|---|
| `artifacts/acce_c_emb/best.pt` | 630104 | `ad9ffc204acd22419ea476b367149588047ead91d2b2b023166f141fbf862f4c` | PASS (`dict`) |
| `artifacts/acce_c_emb/best_aggregate_distill.pt` | 630040 | `276ec1f2ca2c2c94d33d86170b4a95f133b734f3d9cac1194dde930994e82d20` | PASS (`dict`) |
| `artifacts/acce_c_emb/best_residual_only.pt` | 630104 | `a26528ee24da8f2fa1de809920cc201bae5c8df6bf0b90fe1ee732671be37753` | PASS (`dict`) |
| `artifacts/acce_c_st/best.pt` | 630104 | `4990a9ef7de50fc8e66a1dfc1d33f0046a0574698a4d7029ed992b54d0e94ad6` | PASS (`dict`) |
| `artifacts/acce_c_st/best_aggregate_distill.pt` | 630040 | `ba4dcf574be4e69cd294cd225484ccb9ab342ee8173269687691cc5a74ac11bc` | PASS (`dict`) |
| `artifacts/acce_c_st/best_residual_only.pt` | 630104 | `6509b0edd1b96b87505cf753b5e0dbb807b56667f0bfcbe755fa8d0af5cb6409` | PASS (`dict`) |
| `artifacts/acce_d/best.pt` | 441245 | `c8bafc871a1279c221c49825ef790f2f7fff6205584205904dab2d8991509388` | PASS (`dict`) |
| `artifacts/arch_model.pt` | 645301 | `76cbf7d716cc20b3484820240643c328a7aab9a236d63160db1ca43ce46e740d` | PASS (`dict`) |
| `artifacts/phase_1.pt` | 640512 | `7cbc45e99f85f2300799548a288b6f5ef56abe4ed3245c58a17f2cbe1b838113` | PASS (`dict`) |
| `artifacts/phase_2.pt` | 640512 | `77740acfbba566076d326a893360332a61db3bc62dd7383f2d61c53275bb9d56` | PASS (`dict`) |
| `artifacts/phase_3.pt` | 640512 | `ec039dbc1d5971ba520b0fcc76ef6d183227274a8e72515e1062e770a557f54b` | PASS (`dict`) |
| `artifacts/super_finetuned/best.pt` | 636107 | `82b5320c324643a32033fda227a8da8e6ff94fa9341fd4e34f380285576e5518` | PASS (`dict`) |

## Sauvegardes du registre

- `/mnt/data/ARCH_ULTIME_REGISTRE_TRAVAIL.md` — 44631 octets ; SHA-256 `fab9b65f517b7b72379e28d70746e68a1533e1eca5eca3112c2718d1a64b59b1`.
- `/mnt/data/ARCH_ULTIME_REGISTRE_TRAVAIL_20261222_REPRISE.bak` — 43846 octets ; SHA-256 `564f725a9979ca4e9d31b7262a4e6aaa469a80cc7e8a0f125cf2e700233fffb9`.
- `/mnt/data/ARCH_ULTIME_REGISTRE_TRAVAIL_20261222_RECOVERY_AUDIT.bak` — 44631 octets ; SHA-256 `fab9b65f517b7b72379e28d70746e68a1533e1eca5eca3112c2718d1a64b59b1`.
- Le premier chemin historique `/mnt/data/ARCH_ULTIME_REGISTRE_TRAVAIL.md.bak` n’est pas présent dans le montage actuel.

## Limite de récupération et action nécessaire

La récupération bit-à-bit des poids ARCH_ULTIME exige les octets d’un checkpoint réel ou d’une archive de sauvegarde. Aucun de ces octets n’est actuellement accessible dans cette session. Une ligne du registre, une métrique, un journal de conversation ou une capture vidéo ne permet pas de reconstituer les tenseurs exacts. Pour une récupération fidèle (sans réentraînement ni substitution), il faut rendre disponible le répertoire/ZIP de sauvegarde contenant au minimum `best.pt` ou `latest.pt`, idéalement avec `tokenizer.json`, `config`, rapports et baseline. Après réception, il faudra vérifier SHA-256, chargement strict de la state_dict, dimensions, métadonnées d’étape et dépendances avant réutilisation.

## Intégrité du présent rapport

Ce rapport est un constat forensique de l’état du montage au 2026-12-22. Il ne transforme pas l’absence locale en affirmation sur tous les supports externes. Les sources originales et les checkpoints ARCH 1.0 n’ont pas été modifiés.

---

# ARCH_ULTIME recovery forensic audit — 22 December 2026 (English)

## Executive result

**The ARCH_ULTIME model binaries declared in the work register are not present in the filesystems accessible to this session.** This finding is limited to the mounts and archives inspected here. It does not prove that the files never existed or that the user has no external copy. The register records that saves were declared and names their expected paths; it does not contain the checkpoint bytes and therefore cannot reconstruct the exact weights by itself.

## Search scope

- Searched for model/checkpoint files (`.pt`, `.pth`, `.ckpt`, `.safetensors`) and `ARCH_ULTIME` names under `/mnt`, `/tmp`, `/home`, `/root`, and the accessible local filesystem.
- Recursively inspected `/mnt/data`, the historical `/mnt/data/ARCH_ULTIME_WORK/` path, `/mnt/data/ARCH_ULTIME_RECOVERY/`, and the visible PDF-render staging tree.
- Checked the Python execution kernel: it is a fresh kernel with no previous model objects or variables retained.
- Inspected the uploaded source archive and its nested ARCH 1.0 release, including ZIP integrity and member names.

## Declared ARCH_ULTIME paths

Every declared ARCH_ULTIME checkpoint path listed in the French section (including the 110-step candidates, the partial phase-1 checkpoint, `latest.pt`, the three phase checkpoints, `best.pt`, and the matched Transformer checkpoint) is absent from the current mount. The historical `/mnt/data/ARCH_ULTIME_WORK/` directory is also absent. The recovery implementation tree exists but currently contains zero files; its checkpoint directory is empty.

Register entries R-0111 through R-0135 mark several files under `/mnt/data/ARCH_ULTIME_WORK/implementation/` as completed. Those paths are not mounted in the current environment, so historical register status is not treated as present-day byte-level verification.

## Source archives

- The user archive `/mnt/data/Livraison_ARCH_Bensalem_Nassim(1).zip` is 18,763,761 bytes; its ZIP integrity test passes; it has 28 entries; it contains no binary model checkpoint.
- The nested `ARCH_1_0_ACCE_RELEASE.zip` is 13,655,316 bytes; its ZIP integrity test passes; it has 292 entries; it contains ARCH 1.0 release artifacts but no file named ARCH_ULTIME or ARCH_ULTIMATE.

## Recovered checkpoints — ARCH 1.0 only

Twelve `.pt` files were found in `ARCH_1_0_ACCE_RELEASE/artifacts/`. All 12 load successfully with `torch.load(..., weights_only=True)` under PyTorch 2.10.0+cpu. These are ARCH 1.0/ACCE reference weights, not ARCH_ULTIME weights, and must not be substituted or relabeled as such. Their exact byte sizes and SHA-256 hashes are provided in the French table above.

## Register backups

The current register and its two available recovery snapshots have been hashed. The original historical path `/mnt/data/ARCH_ULTIME_REGISTRE_TRAVAIL.md.bak` is not present in the current mount. The register backup files that are present are copies of the register, not copies of model checkpoints.

## Recovery boundary and required input

Bit-exact recovery of ARCH_ULTIME requires the bytes of an actual checkpoint or backup archive. No such bytes are currently accessible in this session. A register line, a metric, a conversation log, or a video recording cannot reconstruct the exact tensors. To recover the exact trained model without retraining or substitution, the checkpoint backup directory or ZIP must be made available, containing at least `best.pt` or `latest.pt`; ideally it should also contain `tokenizer.json`, configuration, training/evaluation reports, and the baseline checkpoint. On receipt, the files must be checked by SHA-256, strict state-dictionary loading, tensor dimensions, training-step metadata, and dependency compatibility.

## Integrity statement

This is a forensic statement about the mounted environment on 22 December 2026. It does not make a claim about external drives, user-side folders, or other systems not mounted in this session. The uploaded original sources and the recovered ARCH 1.0 checkpoints were not modified.

---

# Reconstruction complète après constat de non-récupération — 22 décembre 2026

## Distinction sans ambiguïté

Les checkpoints historiques ARCH_ULTIME attendus sous `/mnt/data/ARCH_ULTIME_WORK/` n'ont pas été retrouvés dans le système de fichiers visible de cette session ni dans les deux ZIP sources. Le registre historique R-0111 à R-0135 prouve que des sauvegardes ont été consignées comme réalisées et donne des chemins, mais ne contient pas les octets des tensors. La recherche root a porté sur le système de fichiers visible du conteneur, en excluant les pseudo-systèmes `/proc`, `/sys`, `/dev`; elle ne permet pas d'inspecter un stockage externe, un volume non monté, ni les snapshots internes de la plateforme.

Aucune tentative de réécriture d'un modèle ARCH 1.0 sous un nom ARCH_ULTIME n'a été faite. Les poids de reconstruction ont une nouvelle identité : `0.2.0-reconstructed`, corpus version `arch-ultime-fr-sections-v1`, seed `20261222`.

## Emplacement de reconstruction

Racine de travail : `/mnt/data/ARCH_ULTIME_PERMANENT/`. Il s'agit d'un espace de travail persistant au fil des opérations de cette session/container et contenu dans le répertoire de livraison. Il ne faut pas assimiler le nom `PERMANENT` à la garantie d'un stockage externe ou d'une conservation indéfinie par la plateforme ; l'utilisateur doit conserver les archives téléchargées sur son propre stockage.

## État des modèles reconstruits

- ARCH_ULTIME depuis initialisation aléatoire : 1 700/1 700 mises à jour AdamW terminées.
- Transformer causal baseline : 1 700/1 700 mises à jour terminées.
- SFT ARCH_ULTIME : 300/300 mises à jour terminées.
- SFT Transformer : 300/300 mises à jour terminées.
- Checkpoints base, best, latest, phase, SFT et rolling conservés sous `implementation/artifacts/checkpoints/`.
- État des entraînements documenté dans `reports/training_summary_*.json`, `training_history_*.csv` et les configurations.

## Résultats de contrôle

- Corpus : 1 113 chunks uniques (878/109/126) provenant de six sources françaises.
- Modèle ARCH : 109 901 paramètres ; baseline : 107 755, écart 1,9719 %.
- Tests unitaires/intégration : 18 passés dans le runtime de finalisation.
- Calibration HLCTC : validation uniquement, repli observé 4,94 % sur l'échantillon de calibration.
- Évaluation complète recalculée : ARCH CE test interne 2,27577 ; Transformer 2,59085. Latence forward CPU batch1/96 bytes/40 mesures : ARCH médiane 7,232 ms ; Transformer 0,871 ms.
- SFT answer-only : ARCH validation 2,25794 et test 2,29315 ; baseline validation 2,51377 et test 2,50180. Le test SFT ne contient que deux paires.
- Inspection manuelle : les sorties neuronales des deux modèles restent incohérentes. Cette limite est inscrite dans les README et ne doit pas être masquée.
- Mode retrieval BM25 : 12 prompts ont reçu des extraits de source avec provenance ; ces extraits ne sont pas des sorties du réseau.

## Les cinq snapshots demandés

Cinq archives `tar.gz` distinctes sont prévues dans `backups/` avec les scopes listés dans `BACKUP_INDEX.md` : sources/plan ; code/données/tests ; checkpoints entraînés ; évaluation/prompts ; candidat de livraison global. Cinq snapshots du registre sont prévus dans `registry_snapshots/`. Chaque archive et le manifeste final sont hachés SHA-256 et testés avec `tar -tzf`.

## Note sur la qualité

La chaîne complète d'entraînement et d'inférence est exécutée, mais cela n'autorise pas à qualifier le modèle neuronal d'assistant utilisable. L'interface de prompt/réponse existe, les sorties brutes sont préservées, et le gate de qualité conversationnelle est échoué. Le mode retrieval est une extension documentaire distincte et n'est pas utilisé pour embellir les résultats génératifs.

---

# Full reconstruction after the recovery finding — 22 December 2026

## Unambiguous distinction

The historical ARCH_ULTIME checkpoints expected under `/mnt/data/ARCH_ULTIME_WORK/` were not found in the visible filesystem of this session or in either source ZIP. Historical register entries R-0111 through R-0135 show that checkpoints were recorded as saved and list expected paths, but the register does not contain tensor bytes. The root search covered the container's visible filesystem while excluding pseudo-filesystems `/proc`, `/sys` and `/dev`; it cannot inspect external storage, an unmounted volume or platform-internal snapshots.

No ARCH 1.0 weight was renamed or repackaged as ARCH_ULTIME. Reconstructed weights have a new identity: `0.2.0-reconstructed`, corpus version `arch-ultime-fr-sections-v1`, seed `20261222`.

## Reconstruction location

Working root: `/mnt/data/ARCH_ULTIME_PERMANENT/`. This is the session/container workspace preserved across operations in this run and included in the delivery directory. The name `PERMANENT` must not be interpreted as a guarantee of external storage or indefinite platform retention; the user should keep downloaded archives on their own storage.

## Reconstructed model status

- ARCH_ULTIME from random initialization: 1,700/1,700 AdamW updates completed.
- Causal Transformer baseline: 1,700/1,700 updates completed.
- ARCH_ULTIME SFT: 300/300 updates completed.
- Transformer SFT: 300/300 updates completed.
- Base, best, latest, phase, SFT and rolling checkpoints are kept under `implementation/artifacts/checkpoints/`.
- Training state is documented in `reports/training_summary_*.json`, `training_history_*.csv` and configuration files.

## Verification summary

- Corpus: 1,113 unique chunks (878/109/126) from six French sources.
- ARCH model: 109,901 parameters; baseline: 107,755, 1.9719% gap.
- Unit/integration tests: 18 passed in the finalization runtime.
- HLCTC calibration: validation only; 4.94% fallback on the calibration sample.
- Full evaluation recomputed: ARCH internal test CE 2.27577; Transformer 2.59085. CPU forward latency batch1/96 bytes/40 samples: ARCH median 7.232 ms; Transformer 0.871 ms.
- SFT answer-only: ARCH validation 2.25794 and test 2.29315; baseline validation 2.51377 and test 2.50180. The SFT test contains only two pairs.
- Manual inspection: neural outputs from both models remain incoherent. This limitation is stated in the READMEs and must not be hidden.
- BM25 retrieval mode: 12 prompts received provenance-bearing source passages; these passages are not neural outputs.

## The requested five snapshots

Five separate `tar.gz` archives are present under `backups/`, with scopes listed in `BACKUP_INDEX.md`: sources/plan; code/data/tests; trained checkpoints; evaluation/prompts; global release candidate. Five register snapshots are present under `registry_snapshots/`. Each archive and the final manifest are hashed with SHA-256 and checked with `tar -tzf`.

## Quality note

The full training and inference pipeline has run, but this does not justify calling the neural model a usable assistant. The prompt/response interface exists, raw generations are preserved, and the conversational-quality gate is failed. The retrieval mode is a separate document extension and is not used to embellish generative results.


# Addendum de clôture — variantes SFT, preuves de reprise et sauvegardes / Closure addendum — SFT variants, replay evidence and backups

## Français

Cet addendum remplace toute formulation antérieure indiquant que les snapshots seraient seulement « prévus » : à la clôture, les cinq archives `backups/01_source_and_plan.tar.gz` à `backups/05_release_candidate.tar.gz` existent. Le TAR 05 est une image complète du projet et des snapshots 01–04; il s'exclut lui-même pour éviter la récursion. Il a été créé via un fichier temporaire hors de l'arborescence source, puis déplacé atomiquement après lecture intégrale. Les tailles et empreintes définitives sont référencées dans le manifeste `CHECKSUMS.sha256` du ZIP de livraison.

Les deux protocoles SFT sont conservés séparément :

- SFT v1 : ARCH validation CE 2,25794199 / test CE 2,29315500; Transformer validation CE 2,51376871 / test CE 2,50180352.
- SFT v2 (BOS, préfixe 88 octets, cible 8 octets) : ARCH validation CE 2,29743263 / test CE 2,27236529; Transformer validation CE 2,54350434 / test CE 2,49368029.
- Le choix du checkpoint par défaut est basé sur la validation uniquement : SFT v1 est conservé par défaut pour ARCH, car sa CE validation est meilleure que v2. Les deux lignes test ne contiennent que deux questions et ne permettent aucune généralisation.
- Après correction d'une collision de noms de checkpoints de phase, les 300 mises à jour SFT v1 ont été rejouées depuis les poids de base. Les hashes tensoriels finaux concordent exactement entre original et rejeu : ARCH `684526d98111828e7a8567ba7bac1e3a0c584d599dcba22a8c1414a9585f44bd`; Transformer `b335ff4eb8cdfc96869bf2a98d0886dd87b693884cc3dbff10e5dec555b7b3eb`. Les phases v1 rejouées et v2 sont stockées sous des noms disjoints. Les checkpoints finaux v1 n'ont pas été écrasés.

Le vérificateur de livraison doit compter et charger strictement chaque checkpoint `.pt` présent; le compte attendu à la clôture est 62. Il doit aussi confirmer les huit résumés d'entraînement (2 entraînements principaux à 1700 étapes, 2 SFT v1, 2 SFT v2, 2 rejeux v1), les douze prompts par variante, les empreintes du checkpoint reprises dans chaque sortie, les sorties BM25 et la chaîne d'audit NUCLEUS-6. Les générations neuronales sont incohérentes à l'inspection; le mode BM25 fournit uniquement des extraits sourcés et ne doit pas être confondu avec la génération du réseau.

La reconstruction `0.2.0-reconstructed` n'est pas une récupération binaire de l'ancien modèle historique ARCH_ULTIME. Les poids historiques non retrouvés demeurent distincts; aucun poids ARCH 1.0 n'a été rebaptisé. L'archive de livraison et les cinq snapshots doivent être téléchargés puis conservés hors de cet espace de session par l'utilisateur.

## English

This addendum supersedes any earlier wording that described the snapshots as merely “planned”: at closure, all five archives `backups/01_source_and_plan.tar.gz` through `backups/05_release_candidate.tar.gz` are present. TAR 05 is a complete project image plus snapshots 01–04; it excludes itself to prevent recursion. It was generated through a temporary file outside the source tree and atomically moved into place only after a full read. Final sizes and digests are recorded in `CHECKSUMS.sha256` at the root of the delivery ZIP.

Both SFT protocols are retained separately:

- SFT v1: ARCH validation CE 2.25794199 / test CE 2.29315500; Transformer validation CE 2.51376871 / test CE 2.50180352.
- SFT v2 (BOS, 88-byte prefix, 8-byte target): ARCH validation CE 2.29743263 / test CE 2.27236529; Transformer validation CE 2.54350434 / test CE 2.49368029.
- The default checkpoint is selected using validation only: ARCH keeps SFT v1 as default because its validation CE is lower than v2. Each test split has only two questions and cannot support generalization claims.
- After fixing a phase-checkpoint naming collision, the 300 SFT v1 updates were replayed from base weights. Final tensor hashes match exactly between original and replay: ARCH `684526d98111828e7a8567ba7bac1e3a0c584d599dcba22a8c1414a9585f44bd`; Transformer `b335ff4eb8cdfc96869bf2a98d0886dd87b693884cc3dbff10e5dec555b7b3eb`. Replayed v1 and v2 phase checkpoints use disjoint names. Original v1 best/latest checkpoints were not overwritten.

The release verifier must count and strictly load every `.pt` checkpoint; expected closure count is 62. It must also confirm all eight training summaries (two 1,700-step main runs, two SFT v1, two SFT v2, two v1 replays), twelve prompts for each variant, checkpoint digests embedded in generated outputs, BM25 output, and the NUCLEUS-6 audit chain. Neural generations remain incoherent on inspection; BM25 provides only sourced excerpts and must not be represented as network generation.

Reconstruction `0.2.0-reconstructed` is not a bit-exact recovery of the earlier historical ARCH_ULTIME model. The unrecovered historical weights remain distinct; no ARCH 1.0 weights were relabeled. The delivery archive and five snapshots should be downloaded and retained by the user outside this session workspace.


## Validation reproductible après extraction / Reproducible post-extraction validation

Sur le paquet final extrait, la commande d'intégrité `python release/verify_release.py --skip-tests` a passé les 490 hashes SHA-256, les deux manifestes source (24 et 268 fichiers), les cinq TAR (1 465 membres lus), les cinq snapshots du registre, les 62 checkpoints chargés strictement, les huit résumés d'entraînement, les huit artefacts prompt et les six journaux NUCLEUS-6. La suite séparée `PYTHONPATH=src python -m pytest -q tests` passe 18/18; `python -m compileall -q src scripts tests` passe également. Le vérificateur accepte aussi l'option sans `--skip-tests` pour tenter de regrouper les étapes, mais les commandes séparées ci-dessus sont celles mesurées et validées dans cet environnement.

On the extracted final package, `python release/verify_release.py --skip-tests` passed all 490 SHA-256 entries, both source manifests (24 and 268 files), all five TAR archives (1,466 members fully read), five register snapshots, strict loading of all 62 checkpoints, eight completed training summaries, eight prompt artifact files and six NUCLEUS-6 logs. The separate `PYTHONPATH=src python -m pytest -q tests` run passed 18/18; `python -m compileall -q src scripts tests` also passed. The verifier also offers a combined mode without `--skip-tests`, but the separate commands above are the commands measured and verified in this environment.
