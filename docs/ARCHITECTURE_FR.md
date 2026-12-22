# ARCH_ULTIME — formalisation et correspondance avec le code

## 1. Statut scientifique et règle de traçabilité

Le document source `sources/extracted/ARCH_modele_ultime_FR.md` porte le statut de **proposition technique consolidée et de recherche, non validée expérimentalement**. Il indique explicitement que les concepts de corde, tension, résonance et gravité sémantique sont des abstractions algorithmiques, pas des phénomènes physiques établis. Il ne démontre ni AGI, ni supériorité générale sur les Transformers, ni avantage quantique.

Ce document distingue trois catégories :

- **Exigence source** : mécanisme explicitement décrit dans la proposition ARCH_ULTIME ou dans les sources corrigées.
- **Choix d'implémentation** : forme numérique déterminée pour rendre le mécanisme exécutable et testable.
- **Écart / extension** : propriété non implémentée, ou ajout qui ne doit pas être attribué au formalisme source.

Les chemins cités ci-dessous sont relatifs au répertoire `implementation/`, sauf mention contraire.

## 2. Représentation typée — CHAR, ST, EMB, HME

### Contrat source

Pour chaque élément/token `i`, la proposition conserve des vues distinctes :

\[
x_i=(x_i^{char},x_i^{st},x_i^{emb},x_i^{hme}),\qquad
z_i=\sum_q M_{i,q}P_qx_i^{(q)}.
\]

Une fusion ne doit se produire qu'après projection vers une dimension commune et application d'un masque de modalité. Des vues de dimensions différentes ne doivent pas être additionnées directement.

### Implémentation

Dans `src/arch_ultime/model.py::TypedEmbedding` :

| Vue | Calcul concret | Dimension intermédiaire |
|---|---|---:|
| CHAR | Embedding de l'identifiant octet (vocabulaire 259), projection linéaire | 24 → 48 |
| ST | Catégorie déterministe parmi 6 types (lettre/non-ASCII, espace, chiffre, ponctuation, contrôle, token spécial), embedding puis projection | 12 → 48 |
| EMB | Embedding appris du token octet puis projection | 24 → 48 |
| HME | Deux convolutions causales de noyaux 3 et 7 appliquées à EMB, avec padding exclusivement à gauche | 48 → 48 |

Les quatre vues sont empilées et fusionnées par moyenne masquée. `view_mask` accepte une forme `[batch, temps, 4]`; par défaut les quatre vues textuelles sont actives.

### Limites

- Les quatre vues sont des vues calculées à partir du **même flux texte octet**. Il n'existe pas de véritable encodeur image, audio, vidéo ou capteur. La multimodalité de la proposition n'est donc pas réalisée.
- Les masques sont implémentés, mais la détection d'une modalité réellement absente n'est pas reliée à un pipeline d'entrée multimodale.
- La promotion/dégradation dynamique des niveaux DToken n'est pas implémentée ; la classe de structure `ST` décrit des types d'octets, et HLCTC route sur un score de confiance.
- Le tokenizer est UTF-8 byte-level (256 octets + PAD/BOS/EOS = 259 identifiants), pas BPE/SentencePiece. Le contexte configuré est de 96 octets, et non 96 mots.

## 3. Super-Cordes

### Contrat source

L'état source est présenté sous la forme :

\[
CS_i=(p_i,\tau_i,\chi_i,\theta_i,c_i,z_i,t_i),
\]

où les champs représentent position latente, tension/activation, signature, chaleur/priorité, confiance, contenu latent et métadonnées temporelles.

### Implémentation

Dans `src/arch_ultime/cord.py::SuperCordEncoder` :

- `position`: projection linéaire vers 16 dimensions ;
- `tension`: projection scalaire avec `tanh` ;
- `signature`: projection 16D puis normalisation L2 ;
- `heat`: projection scalaire avec `sigmoid` ;
- `confidence`: projection scalaire avec `sigmoid` ;
- `latent`: copie du vecteur d'entrée de dimension `d_model` ;
- `time_index`: position temporelle normalisée dans `[0,1]` pour la séquence courante (0 pour une séquence singleton).

La confiance est un **score de routage** ; la calibration HLCTC ci-dessous ne la transforme pas en probabilité statistiquement calibrée.

## 4. CordeDLia — dissimilarité, pas métrique démontrée

### Contrat source

La proposition combine position, différence de tension, dissimilarité de signature et différence de chaleur avec des poids non négatifs :

\[
d_C(i,j)=\alpha\widetilde{\|p_i-p_j\|}
+\beta\widetilde{|\tau_i-\tau_j|}
+\delta(1-\operatorname{Sim}(\chi_i,\chi_j))
+\lambda(1-\operatorname{Sim}(\theta_i,\theta_j)).
\]

Sans preuve des axiomes (positivité stricte, symétrie, inégalité triangulaire), le résultat doit être appelé dissimilarité.

### Implémentation

`src/arch_ultime/cord.py::CordeDLia` :

1. apprend quatre poids via `softplus`, donc non négatifs ;
2. les normalise pour que leur somme soit 1 ;
3. lisse la norme de position avec `sqrt(sum(diff²)+1e-8)` afin d'avoir une dérivée finie à distance nulle ;
4. borne la composante de position par `r/(1+r)` ;
5. utilise `|Δtension|`, `1-cos(signature)` et `|Δchaleur|` pour les trois autres composantes ;
6. borne le résultat final à `[0,2]`.

La même famille de composantes est utilisée pour pénaliser les scores de candidats dans Attention-Revers. Les poids sont appris avec le modèle, puis gelés dans le checkpoint choisi.

**Non-garantie :** `CordeDLia` n'est pas certifiée comme métrique mathématique.

## 5. Attention-Revers

### Contrat source

La proposition recommande une sélection de candidats `TopK`, un agrégateur pondéré, puis un repli vers attention exacte/partielle lorsque la confiance est faible, les scores ambigus ou un signal OOD le requiert. Elle ne prétend pas que l'attention classique est inutile.

### Implémentation

`src/arch_ultime/attention.py::AttentionRevers` :

- projections LoRA Q/K/V/sortie ;
- score contenu `q·k/√d` ;
- soustraction d'une pénalité proportionnelle à la dissimilarité CordeDLia ;
- candidats limités à une fenêtre causale glissante `W=24` ;
- sélection `top_k=6` ;
- agrégation softmax des valeurs sélectionnées ;
- repli dense causal exact sur les lignes de requêtes dont le niveau HLCTC est 2 (confiance sous le seuil bas) ou dont la marge top-1/top-2 est inférieure au seuil d'ambiguïté.

La partie sparse a un coût dominant approximatif `O(B·T·W·d)` plus le coût TopK. Si `R` positions déclenchent le repli, celui-ci ajoute approximativement `O(R·T·d)`. Quand de nombreuses positions se replient, le gain de parcimonie diminue.

### Limites

- Aucun détecteur OOD indépendant n'est actuellement implémenté ; seuls le score de confiance et la marge sont utilisés pour déclencher le repli.
- Le repli calcule l'attention sur tout le préfixe causal disponible, pas seulement sur la fenêtre locale.
- Les seuils finaux sont calibrés sur un échantillon de validation au checkpoint de 1 700 pas ; le taux de repli mesuré sur cet échantillon est de 4,94 %. Ce taux n'est pas une garantie pour d'autres distributions.

## 6. CRC — champ de résonance contextuelle

`src/arch_ultime/attention.py::CRCField` effectue une agrégation cumulative causale des représentations déjà agrégées par attention :

\[
F_t=\begin{cases}
\frac{\sum_{i\le t}c_i a_i}{\sum_{i\le t}c_i},&\sum_{i\le t}c_i>10^{-8},\\
0,&\text{sinon.}
\end{cases}
\]

Le champ est multiplié par une porte scalaire apprise (`sigmoid(gate)`) et ajouté à l'état attentif. Le cas de dénominateur nul désactive explicitement le champ ; l'epsilon protège la division, mais ne définit pas à lui seul le cas nul.

C'est une réalisation causale concrète du champ normalisé ; ce n'est pas une implémentation exhaustive d'une somme arbitraire à deux indices pour toutes les couches ou toutes les modalités. Le calcul de confiance entropique cité dans le texte source n'est pas une sortie séparée dans ce prototype.

## 7. LoRA et entraînement

`LoRALinear` utilise :

\[
W'=W+\frac{\alpha}{r}BA.
\]

Le rang du modèle est `r=2`; l'alpha par défaut des couches LoRA est `8`. Les couches Q/K/V/sortie et les projections MLP ARCH sont adaptables.

La fonction `set_lora_only_trainable()` sait geler les poids de base et ne laisser entraînables que `lora_A`/`lora_B`, mais **elle n'a pas été activée pour les entraînements livrés**. Le pré-entraînement et le SFT ont optimisé tous les paramètres du réseau. LoRA est donc présent comme branche additive, mais l'expérience n'est pas un fine-tuning LoRA-only.

## 8. ADN_emb et MPS-ADN

`src/arch_ultime/memory.py` fournit un codec Tensor-Train / Matrix Product State classique (TT-SVD) :

- padding à une longueur puissance de deux ;
- décomposition SVD séquentielle, rang maximal configurable (`8` par défaut) ;
- mesure d'erreur relative de reconstruction ;
- retour exact FP32 brut si l'erreur dépasse la tolérance ;
- métadonnées de forme, checksum, version, principal ACL et TTL ;
- cache de capacité bornée avec éviction FIFO.

Il s'agit d'un algorithme classique de décomposition tensorielle, pas d'un calcul quantique et aucun avantage quantique n'est revendiqué.

**Écart d'intégration :** le codec et le cache sont implémentés/testés, mais ne constituent pas un cache K/V d'attention intégré à chaque couche. Dans `ARCH_N`, le cache porte sur la sortie générée en mode déterministe (`temperature <= 0`). Le mode sampling par défaut ne l'utilise pas. Le stockage d'ADN_emb/K/V de la proposition n'est donc que partiellement réalisé.

## 9. ARCH_S, ARCH_N et HLCTC

- `ARCH_S` est le réseau spécialisé : `TypedEmbedding`, blocs ARCH, attention, MLP et tête de prédiction.
- `ARCH_N` est le wrapper d'orchestration : autorisation NUCLEUS-6, tokenisation byte-level, génération, cache déterministe, sélection du niveau de routage et audit.
- `HLCTC` transforme la confiance en niveaux déterministes 0/1/2 selon deux seuils versionnés. Le niveau 2 déclenche le repli dense dans Attention-Revers.

**Limite :** ARCH_N ne réalise pas encore la planification cognitive, l'appel de multiples experts ou une orchestration hiérarchique complexe. HLCTC ne route pas vers des modèles spécialisés séparés ; il pilote essentiellement les niveaux de traitement et le repli.

## 10. NUCLEUS-6 — gouvernance locale

`src/arch_ultime/governance.py::NUCLEUS6` :

- vérifie une allowlist de principaux chargée depuis `configs/security_policy.json` ;
- refuse les requêtes non autorisées et les identifiants vides/rejoués ;
- exige une autorisation préalable avant l'écriture d'un événement ;
- lie les lignes d'audit par SHA-256 à partir du hash précédent ;
- vérifie la chaîne au redémarrage, détecte la falsification et les IDs dupliqués ;
- effectue `flush` et `fsync` après append.

**Limite de sécurité importante :** la policy fournie est une allowlist locale de démonstration (`local`, `evaluation`). Il n'y a ni authentification cryptographique d'identité, ni signature HMAC/Ed25519, ni gestion centrale des secrets, ni durcissement OS du fichier de log. NUCLEUS-6 n'est pas un système d'identité de production.

## 11. Extension d'interrogation documentaire séparée

`src/arch_ultime/retrieval.py` ajoute un index BM25 déterministe sur les segments source. `grounded_chat.py` et `run_grounded_prompts.py` renvoient le texte exact, le chemin source, la section et le hash du segment. Ce mécanisme est explicitement une **extension documentaire**, pas une composante du score neuronal source ni une réponse générée par le modèle. Il existe parce que les sorties neuronales brutes restent incohérentes ; il ne les masque pas.

## 12. Pipeline d'inférence implémenté

1. NUCLEUS-6 vérifie principal et anti-rejeu.
2. Le prompt UTF-8 devient des identifiants octet et BOS.
3. `ARCH_S` calcule CHAR/ST/EMB/HME puis la fusion projetée.
4. Chaque bloc calcule les états Super-Cordes.
5. CordeDLia ajuste les scores de candidats.
6. Attention-Revers sélectionne les candidats causaux top-k.
7. HLCTC/marge déterminent un repli dense exact sur les positions incertaines.
8. CRC ajoute son agrégat causal si le dénominateur est non nul.
9. Le réseau prédit le prochain octet ; le décodage applique température/top-p/pénalité répétition.
10. ARCH_N enregistre les hashes prompt/réponse, la route et la politique de cache.

Le mode retrieval suit une voie distincte : BM25 → extraits exacts → métadonnées de provenance → NUCLEUS-6. Il ne passe pas par la tête de génération neuronale.

## 13. Références sources principales

- `sources/extracted/ARCH_modele_ultime_FR.md` — proposition consolidée, sections 1 à 11.
- `sources/extracted/ARCH_ultimate_model_EN.md` — version anglaise.
- `sources/extracted/Arch_1_0_corrige_FR.tex` et `Arch_2_0_corrige_FR.tex` — sources LaTeX corrigées.
- `sources/extracted/all_hl_modifier_corrige_FR.md` — révision du document HL.
- `sources/extracted/originaux/Arch_1_0.tex` et `Arch_2_0.tex` — originaux.
- `sources/extracted/SHA256_MANIFEST.txt` — manifeste de l'archive utilisateur.

Les choix d'implémentation ci-dessus ne doivent pas être lus comme des équations supplémentaires attribuées à l'auteur de la proposition.
