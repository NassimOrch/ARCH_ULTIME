# ARCH_ULTIME — protocole expérimental et résultats

## 1. Périmètre

Cette évaluation compare la reconstruction ARCH_ULTIME à un Transformer causal compact. Elle ne compare pas ARCH à de grands modèles pré-entraînés et ne permet aucune conclusion générale sur la supériorité d'une famille d'architecture.

Environnement effectif : Python 3.13.5, PyTorch 2.10.0+cpu, CPU mono-thread, CUDA indisponible.

## 2. Données

Le corpus principal comporte 1 113 segments uniques issus de six sources françaises :

| Split | Segments |
|---|---:|
| Train | 878 |
| Validation | 109 |
| Test interne | 126 |
| Total | 1 113 |

Séparation : hachage modulo 100 de la combinaison `source_id|section`, train sous 80, validation sous 90, test sinon. Tous les chunks d'une même section d'une même source restent dans le même split. La déduplication porte sur SHA-256 du texte normalisé exact.

Sources : ARCH 1.0 corrigé FR, ARCH 2.0 corrigé FR, `all_hl_modifier_corrige_FR.md`, proposition ARCH_ULTIME FR et TeX originaux ARCH 1.0/2.0. Les trois PDF ont été extraits en texte et hachés pour audit, mais leur contenu n'a pas été ajouté une seconde fois quand il est déjà représenté par les sources TeX/Markdown.

**Limites de données :** corpus petit, uniquement français pour le modèle, issu des documents du projet. Des formulations proches peuvent subsister entre sources originales/corrigées malgré la déduplication exacte. Aucun benchmark OOD externe ni corpus généraliste indépendant n'a été fourni.

## 3. Modèles et budget

| Paramètre | ARCH_ULTIME | Baseline Transformer |
|---|---:|---:|
| Paramètres | 109 901 | 107 755 |
| Écart relatif | 1,9719 % | 1,9719 % |
| Vocabulaire | 259 octets/tokens de contrôle | identique |
| Contexte | 96 octets | 96 octets |
| Couches | 2 blocs ARCH | 1 bloc Transformer causal single-head |
| Optimiseur | AdamW | AdamW |
| Mises à jour | 1 700 | 1 700 |
| Graine | 20261222 | 20261222 |
| Régime de batch | 8 aux pas 1–650, puis 4 aux pas 651–1700 | identique |
| Matériel | CPU, 1 thread | identique |

Les checkpoints sont sauvegardés atomiquement toutes les 10 mises à jour ; des snapshots roulants sont écrits à plusieurs jalons. L'optimiseur et les états RNG sont inclus dans les checkpoints `latest` et de phase, ce qui permet une reprise.

Le checkpoint `best` est sélectionné par CE périodique sur un sous-ensemble déterministe de validation (au plus 16 documents, jusqu'à quatre fenêtres de contexte par document). Le rapport final recalcule les scores sur l'intégralité des splits validation et test. Le score CE `best_validation_ce_from_training` ne doit donc pas être confondu avec la CE de validation complète.

## 4. Résultats pré-entraînement — évaluation intégrale

| Mesure | ARCH_ULTIME | Transformer |
|---|---:|---:|
| Paramètres | 109 901 | 107 755 |
| CE validation complète | 2,28173698 | 2,59376956 |
| Perplexité validation | 9,79367308 | 13,38011384 |
| Octets évalués validation | 55 221 | 55 221 |
| CE test interne | 2,27576698 | 2,59084972 |
| Perplexité test interne | 9,73538295 | 13,34110296 |
| Octets évalués test | 55 675 | 55 675 |

Ces métriques sont des CE/perplexités **par octet UTF-8**, et non des perplexités BPE comparables directement à celles de grands LLM. ARCH obtient une CE plus basse sur ce corpus interne ; cela ne prouve pas une généralisation externe.

## 5. Latence forward CPU

Protocole : batch 1, séquence de 96 octets, 5 passages d'échauffement, 40 appels mesurés, CPU mono-thread. Mesure du `forward` uniquement, sans tokenisation ni génération autorégressive complète.

| Mesure | ARCH_ULTIME | Transformer |
|---|---:|---:|
| Médiane | 7,232 ms | 0,871 ms |
| P95 | 10,517 ms | 2,415 ms |
| P99 | 12,682 ms | 3,050 ms |
| Débit théorique de ce forward | 13 274 octets/s | 110 178 octets/s |

La mesure est sensible à la charge CPU ambiante et n'est pas un benchmark multi-machine. Dans cet environnement, le forward ARCH est plus lent que le Transformer ; le mécanisme de sélection parcimonieuse ne compense pas ses coûts de projection et de calcul CordeDLia à cette petite taille de contexte.

## 6. Calibration HLCTC / repli dense

Les seuils sont calibrés uniquement sur validation au checkpoint 1 700, sur 53 042 valeurs confiance et 53 042 marges. Seuils retenus :

- `route_low_threshold = 0.0854114145`
- `route_high_threshold = 0.6118408442`
- `ambiguity_margin = 0.0253373086`
- fraction de repli observée sur l'échantillon de calibration : 0,0493571 (4,94 %)

Cette procédure vise un repli proche de 5 % et inférieur à 10 % sur l'échantillon. Elle n'est pas une calibration probabiliste et ne garantit pas le même taux sur d'autres données.

## 7. Ajustement supervisé prompt/réponse

Le SFT contient 12 paires issues des sections 2–11 de la proposition FR :

- P01–P08 : 8 paires train ;
- P09–P10 : 2 paires validation ;
- P11–P12 : 2 paires test.

Les réponses sont les corps des sections sources, extraits verbatim. Chaque modèle reçoit 300 mises à jour supplémentaires ; tous les paramètres sont entraînés, et pas seulement les matrices LoRA.

**Variante v1** (préfixe initial, 48 octets cibles) :

| Modèle | CE answer-only val avant | Après | CE answer-only test avant | Après |
|---|---:|---:|---:|---:|
| ARCH_ULTIME | 2,4059 | 2,2579 | 2,3105 | 2,2932 |
| Transformer | 2,6581 | 2,5138 | 2,5432 | 2,5018 |

**Variante v2** (BOS, contexte 96 octets, préfixe 88/cible 8) :

| Modèle | CE answer-only val avant | Après | CE answer-only test avant | Après |
|---|---:|---:|---:|---:|
| ARCH_ULTIME | 2,4147 | 2,2974 | 2,3157 | 2,2724 |
| Transformer | 2,6578 | 2,5435 | 2,5528 | 2,4937 |

Le checkpoint SFT par défaut d'ARCH reste v1 car sa CE de validation (2,2579) est meilleure que celle de v2 (2,2974). Les CE test ne servent pas à sélectionner. Le test SFT n'est constitué que de deux questions. Ces chiffres démontrent un ajustement à un micro-corpus source, pas une capacité générale de question-réponse. Les deux variantes restent livrées.

## 8. Inspection des générations réelles

Douze prompts P01–P12 ont été exécutés sans retouche. Les fichiers principaux sont :

**SFT v1** (métadonnée de checkpoint `best_*_sft.pt`) :

- `reports/prompts/responses_arch_final_sft_300_v2.jsonl` et `.csv` ;
- `reports/prompts/responses_baseline_final_sft_300_v2.jsonl` et `.csv` ;
- `reports/prompts/generation_summary_final_sft_300_v2.json` ;
- `reports/prompts/nucleus6_inference_audit_final_sft_300_v2.jsonl`.

**SFT v2** (métadonnée de checkpoint `best_*_sft_v2.pt`) :

- `reports/prompts/responses_arch_final_sft_v2_300.jsonl` et `.csv` ;
- `reports/prompts/responses_baseline_final_sft_v2_300.jsonl` et `.csv` ;
- `reports/prompts/generation_summary_final_sft_v2_300.json` ;
- `reports/prompts/nucleus6_inference_audit_final_sft_v2_300.jsonl`.

L'inspection manuelle des 24 sorties confirme une génération non cohérente : fragments lexicaux, artefacts de formule et absence de réponse fiable au contenu de la question. Aucune sortie n'a été corrigée, filtrée pour embellir les résultats ou présentée comme bonne réponse. Le modèle neural n'est donc pas qualifié d'assistant conversationnel opérationnel.

Un mode BM25 indépendant a également traité les 12 prompts et renvoyé jusqu'à trois passages exacts par question :

- `reports/prompts/responses_grounded_final_v2.jsonl` ;
- `reports/prompts/responses_grounded_final_v2.csv` ;
- `reports/prompts/grounded_summary_final_v2.json` ;
- `reports/prompts/nucleus6_grounded_audit_final_v2.jsonl`.

Ces passages sont extraits des sources avec `source_id`, chemin, section et SHA-256. Ils sont une recherche documentaire, non une génération du réseau et non un score modèle.

## 9. Tests logiciels

La commande `PYTHONPATH=src pytest -q tests` termine avec **17 tests réussis**. Les tests couvrent notamment :

- dimensions et causalité des vues et des convolutions HME ;
- absence de fuite vers le futur ;
- gradients finis, y compris CordeDLia à distance nulle ;
- cas CRC dénominateur nul ;
- repli dense et routage HLCTC ;
- compression TT-SVD, erreur bornée, fallback exact, ACL/TTL ;
- allowlist NUCLEUS-6, anti-rejeu, chaîne SHA-256 et détection de falsification ;
- interrogation de bout en bout ;
- recherche BM25 et provenance ;
- bornes de schedule batch.

Ces tests prouvent des invariants logiciels locaux, pas la qualité cognitive ni la sécurité de production.

## 10. Conclusion

Le pipeline expérimental est entraîné, checkpointé, interrogable et testé ; la comparaison avec le Transformer compact est documentée. **Le gate de qualité conversationnelle n'est pas passé.** La prochaine étape de recherche devrait augmenter la qualité et la taille du corpus, employer un tokenizer subword, élargir le contexte, obtenir un jeu OOD indépendant, conduire des ablations par module et évaluer les réponses avec des juges indépendants. Il serait incorrect de présenter cette reconstruction comme un assistant général ou une validation de l'architecture ARCH_ULTIME au sens large.
