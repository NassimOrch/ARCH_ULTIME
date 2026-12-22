# ARCH_ULTIME — écarts, limites et décisions formalisées

## 1. Règle générale

Un élément absent du code n'est pas réputé implémenté parce qu'il figure dans une description. Ce document sépare la reconstruction effective, les décisions d'ingénierie et les travaux encore manquants. Les poids livrés sont ceux de la reconstruction 2026-12-22, pas les octets des poids historiques déclarés dans les entrées R-0111 à R-0135.

## 2. Matrice des écarts

| Sujet source | État livré | Choix / écart restant | Effet et prochaine validation |
|---|---|---|---|
| DToken et quatre vues | CHAR/ST/EMB/HME calculées et projetées | Les vues sont toutes dérivées du texte byte-level ; promotion/dégradation DToken absente | Ajouter de vrais encodeurs de modalité et tester les masques avec modalités absentes |
| Super-Cordes | Position, tension, signature, chaleur, confiance, latent et temps normalisé | `t_i` est une position locale normalisée, pas une horloge externe | Définir la sémantique temporelle multi-source si des données temporelles sont fournies |
| CordeDLia | Score borné à quatre composantes, poids positifs normalisés et appris | Aucune preuve des axiomes métriques ; le nom « distance » reste une dissimilarité | Tester symétrie, bornes, robustesse et utilité en ablation ; ne pas le déclarer métrique |
| Attention-Revers | top-k causal dans W=24, repli exact sur préfixe causal | Pas de détecteur OOD ; repli via confiance/marge seulement | Ajouter évaluateur OOD indépendant et mesurer le taux de repli sous shift |
| CRC | Agrégation cumulative causale pondérée par confiance, champ nul si Z=0 | Variante causale spécifique ; pas de confiance entropique exposée séparément | Comparer variantes CRC et ablations ; définir si normalisation doit être par token, couche ou modalité |
| ADN_emb / MPS-ADN | TT-SVD, mesure erreur relative, fallback FP32, checksum/ACL/TTL/FIFO | Pas de cache K/V d'attention intégré ; cache ARCH_N appliqué aux sorties déterministes uniquement | Intégrer K/V et comparer coût compression/reconstruction/cache hit/miss |
| LoRA | branches de faible rang sur projections attention/MLP | Tous les paramètres de base ont été entraînés ; fonction LoRA-only non utilisée | Exécuter une étude LoRA-only séparée et comparer nombre de paramètres entraînables |
| ARCH_S | pile de blocs neuronaux exécutant vues, attention et MLP | Un seul réseau spécialisé ; pas de routeur multi-experts | Ajouter des experts distincts seulement si l'ablation démontre un gain |
| ARCH_N | wrapper d'autorisation, tokenisation, génération, cache déterministe et audit | Pas de planification cognitive ou orchestration d'experts | Définir tâches et interfaces distinctes avant d'étendre le rôle cognitif |
| HLCTC | routage déterministe 0/1/2 avec seuils calibrés sur validation | Ne route pas vers plusieurs modèles ; score non probabiliste | Réévaluer sous OOD et après tout changement de checkpoint |
| NUCLEUS-6 | allowlist locale, anti-rejeu, chaîne SHA-256, fsync, détection de falsification | Pas d'identité authentifiée, signature ou stockage secret externe | Intégrer un fournisseur d'identité/clé et protéger les logs en déploiement réel |
| Multimodalité | aucun encodeur image/audio/vidéo | Les quatre vues actuelles ne sont que des vues texte | Impossible sans données et encodeurs de modalité correspondants |
| Interrogation neurale | CLI complète et génération brute | Réponses générées incohérentes après 1 700 + 300 pas | Gate de qualité non atteint ; augmenter données/tokenizer/contexte puis évaluations humaines |
| Recherche documentaire | BM25 sur les six sources et renvoi d'extraits exacts | Extension séparée ; ne génère pas de réponse et ne remplace pas le réseau | Mesurer recall@k / MRR sur questions annotées et préserver la séparation avec métriques LM |
| Généralisation | splits internes train/val/test | pas d'OOD externe, corpus réduit et versions originales/corrigées proches | Construire un test indépendant à partir de sources non présentes dans l'archive |

## 3. Limites quantitatives importantes

- 1 113 segments principaux : 878 train, 109 validation, 126 test.
- 12 exemples SFT seulement : 8 train, 2 validation, 2 test.
- Deux segmentations SFT ont été entraînées (v1 et v2, 300 pas chacune) ; v1 reste le checkpoint ARCH par défaut, car sa CE de validation est meilleure. Les générations v1/v2 restent incohérentes.
- contexte de 96 octets ; cette longueur est sévèrement limitée pour du langage naturel.
- tokenizer byte-level ; les CE/perplexités sont calculées par octet UTF-8.
- le générateur ne produit pas des réponses fiables ; les 24 sorties finales ARCH/Transformer sont conservées brutes.
- ARCH est environ 8,3 fois plus lent que le Transformer sur la médiane du forward CPU mesuré (un seul protocole ; latence complète de génération non mesurée).
- les seuils de routage visent ~5 % de repli sur un échantillon de validation, sans garantie de stabilité OOD.

## 4. Pourquoi le mode retrieval est séparé

Une réponse BM25 est un extrait de document, pas un texte rédigé par le réseau. La présentation de cette fonction comme génération neuronale constituerait une fausse attribution. Elle est donc fournie avec un nom, une interface, un journal et des données d'évaluation séparés. Les sorties génératives médiocres sont conservées, non masquées.

## 5. Critères à satisfaire avant toute revendication plus forte

1. Corpus beaucoup plus large et séparé des documents de conception ARCH.
2. Tokenizer subword, contexte plus long et entraînement avec budget documenté.
3. Évaluation de génération avec questions indépendantes, exactitude, taux d'hallucination et juges humains.
4. Tests OOD et ablations module par module (CHAR/ST/EMB/HME, CordeDLia, Attention-Revers, CRC, MPS-ADN, LoRA, HLCTC).
5. Comparaison de latence/mémoire à paramètres, matériel, tokenizer et budget comparables, avec mesures répétées.
6. Audit de sécurité externe si NUCLEUS-6 doit protéger des données ou des utilisateurs réels.

## 6. Déclaration finale

La livraison est complète comme **prototype expérimental entraîné, avec code d'inférence, retrieval documentaire, tests et traces**. Elle n'est pas complète comme assistant conversationnel de qualité production, comme implémentation multimodale intégrale, ni comme validation scientifique de toutes les hypothèses ARCH_ULTIME. Ces limites sont mesurées ou explicitement identifiées ; elles ne sont pas dissimulées.
