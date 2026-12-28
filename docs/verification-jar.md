# Vérifier le JAR de Supply Chain

Choisir une exécution de `supply-chain.yml` et contrôler son dépôt, sa
référence et son commit dans GitHub. Pour une PR, prendre le commit de
fusion temporaire testé et la référence `refs/pull/<numéro>/merge`.
Pour une livraison depuis main, exiger `refs/heads/main` et le commit
attendu sur main. Une attestation de PR ne vaut pas attestation de livraison.

Télécharger les artefacts du même run dans un répertoire vide. Utiliser
GitHub CLI avec les valeurs attendues, obtenues indépendamment du bundle.

```bash
repo=Salma-Majri/ebank-devsecops
gh run download "$RUN_ID" -R "$repo" -n jar-syft -D target
gh run download "$RUN_ID" -R "$repo" -n signature-jar -D signature
sha256sum --check signature/jar.sha256
gh attestation verify target/*.jar -R "$repo" --bundle signature/bundle.jsonl \
  --cert-identity "https://github.com/$repo/.github/workflows/supply-chain.yml@$REF" \
  --source-ref "$REF" --source-digest "$COMMIT" --deny-self-hosted-runners \
  --cert-oidc-issuer https://token.actions.githubusercontent.com \
  --predicate-type https://slsa.dev/provenance/v1
```

Le job JAR Provenance contrôle le nom et le SHA-256 du sujet signé. Il
ajoute un octet à une copie temporaire qui conserve le même nom, exige
son rejet puis vérifie encore l'original. Consulter `verification.txt`,
`verified.json` et `modified.log` dans l'artefact `provenance-jar`.
Le job de signature ne lance ni Maven ni le JAR.

Sigstore associe une clé éphémère à l'identité OIDC du workflow.
Pour ce dépôt public, le bundle permet de vérifier la signature, le
certificat et la preuve du journal de transparence. Cosign est un client
de l'écosystème Sigstore pour signer et vérifier notamment des images et
des fichiers. Ici, GitHub CLI vérifie les attestations GitHub.
Le prédicat SLSA Provenance v1 décrit la construction et son origine.
Son utilisation seule ne démontre pas un niveau SLSA particulier.
Les contrôles SCA et Docker restent nécessaires pour rechercher les CVE.
