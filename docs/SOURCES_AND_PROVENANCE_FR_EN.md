# Inventaire des sources et provenance / Source inventory and provenance

## Français

L'archive utilisateur `Livraison_ARCH_Bensalem_Nassim(1).zip` contient 28 entrées ZIP (répertoires inclus), pour 18 763 761 octets compressés et 28 667 602 octets annoncés décompressés dans l'inspection initiale. L'archive imbriquée `ARCH_1_0_ACCE_RELEASE.zip` est conservée comme baseline. Les archives source ont été testées avec les contrôles CRC de ZIP ; les originaux et leurs textes extraits sont conservés sous `sources/`.

### Sources principales répertoriées dans l'archive

- `README_FR.md`, `README_EN.md` : consignes de livraison source.
- `Arch_1_0_corrige_FR.pdf`, `Arch_1_0_corrige_FR.tex`, `Arch_1_0_corrige_EN.md`, `Arch_1_0_EN.md` : ARCH 1.0 corrigé.
- `Arch_2_0_corrige_FR.pdf`, `Arch_2_0_corrige_FR.tex`, `Arch_2_0_corrige_EN.md`, `Arch_2_0_EN.md` : ARCH 2.0 corrigé.
- `all_hl_modifier.pdf`, `all_hl_modifier_corrige_FR.md`, `all_hl_modifier_corrige_EN.md`, `all_hl_modifier_EN.md` : document HL et révision.
- `ARCH_modele_ultime_FR.md`, `ARCH_ultimate_model_EN.md` : proposition technique consolidée ARCH_ULTIME.
- `AUDIT_GLOBAL_FR.md`, `GLOBAL_AUDIT_EN.md` : audits documentaires.
- `registre_corrections_FR.md`, `correction_register_EN.md` : registres de correction.
- `SHA256_MANIFEST.txt` : manifeste fourni.
- `originaux/Arch_1_0.tex`, `originaux/Arch_2_0.tex`, `originaux/theorie_anc_original.rar` : sources d'origine et archive théorique.
- `ARCH_1_0_ACCE_RELEASE.zip` : baseline exécutable ARCH 1.0, séparée de la reconstruction.

Le RAR théorique imbriqué a été ouvert via libarchive ; il a ajouté des matériaux PDF/TeX à l'inventaire. Les PDF de référence totalisent 333 pages selon les métadonnées/rendus vérifiés : ARCH 1.0 corrigé 174 pages, ARCH 2.0 corrigé 92 pages, `all_hl_modifier` 67 pages. Les planches visuelles ont été produites pour le contrôle des PDF. Le contenu PDF a également été extrait en texte pour audit ; le manifeste d'extraction est dans `implementation/data/pdf_text/extraction_manifest.json`.

### Corpus d'apprentissage

Le corpus neural est volontairement construit à partir de six sources textuelles FR (deux TeX corrigés, le Markdown HL corrigé, la proposition ARCH_ULTIME FR et les deux TeX originaux). Les PDF ne sont pas ajoutés une deuxième fois lorsqu'ils reproduisent le contenu source, afin de limiter le double comptage. Le manifeste `implementation/data/corpus_manifest.json` fournit les SHA-256 des sources, le split et le décompte. Le manifeste d'origine de l'archive est conservé séparément ; les hachages de reconstruction sont calculés sur les fichiers copiés localement.

### Intégrité et interprétation

Le manifeste SHA-256 fourni avec la livraison utilisateur a été contrôlé lors de l'inventaire ; l'audit initial a enregistré 24/24 lignes validées. Le ZIP utilisateur et le ZIP imbriqué passent les tests CRC. Les originaux ne sont pas écrasés par la génération du modèle. Les fichiers de données et les checkpoints de reconstruction ont leurs propres empreintes dans les manifestes de livraison.

## English

The user archive `Livraison_ARCH_Bensalem_Nassim(1).zip` contains 28 ZIP entries (including directory entries), with 18,763,761 compressed bytes and 28,667,602 reported uncompressed bytes in the initial inventory. The nested `ARCH_1_0_ACCE_RELEASE.zip` is preserved as a separate baseline. Source archives were checked with ZIP CRC tests; originals and extracted text are retained under `sources/`.

### Main source files in the archive

- `README_FR.md`, `README_EN.md`: original delivery instructions.
- `Arch_1_0_corrige_FR.pdf`, `Arch_1_0_corrige_FR.tex`, `Arch_1_0_corrige_EN.md`, `Arch_1_0_EN.md`: corrected ARCH 1.0.
- `Arch_2_0_corrige_FR.pdf`, `Arch_2_0_corrige_FR.tex`, `Arch_2_0_corrige_EN.md`, `Arch_2_0_EN.md`: corrected ARCH 2.0.
- `all_hl_modifier.pdf`, `all_hl_modifier_corrige_FR.md`, `all_hl_modifier_corrige_EN.md`, `all_hl_modifier_EN.md`: HL document and revision.
- `ARCH_modele_ultime_FR.md`, `ARCH_ultimate_model_EN.md`: consolidated ARCH_ULTIME technical proposal.
- `AUDIT_GLOBAL_FR.md`, `GLOBAL_AUDIT_EN.md`: documentary audits.
- `registre_corrections_FR.md`, `correction_register_EN.md`: correction registers.
- `SHA256_MANIFEST.txt`: supplied manifest.
- `originaux/Arch_1_0.tex`, `originaux/Arch_2_0.tex`, `originaux/theorie_anc_original.rar`: original sources and theory archive.
- `ARCH_1_0_ACCE_RELEASE.zip`: executable ARCH 1.0 baseline, kept separate from this reconstruction.

The nested theory RAR was opened with libarchive and added PDF/TeX materials to the inventory. The main reference PDFs total 333 pages according to verified metadata/renders: corrected ARCH 1.0 174 pages, corrected ARCH 2.0 92 pages and `all_hl_modifier` 67 pages. Visual contact sheets were generated for PDF inspection. PDF text was also extracted for audit; its extraction manifest is at `implementation/data/pdf_text/extraction_manifest.json`.

### Training corpus

The neural corpus is deliberately built from six French text sources (two corrected TeX files, corrected HL Markdown, the French ARCH_ULTIME proposal and two original TeX files). PDFs are not added a second time when they duplicate source text, to reduce double counting. `implementation/data/corpus_manifest.json` records source SHA-256 values, split policy and counts. The archive's supplied manifest is preserved separately; reconstruction hashes are computed from the locally copied files.

### Integrity and interpretation

The user-supplied SHA-256 manifest was checked during inventory; the initial audit recorded 24/24 listed entries passing. The outer user ZIP and nested ZIP pass CRC checks. Originals are not overwritten by model generation. Reconstruction data and checkpoints have their own hashes in the release manifests.
