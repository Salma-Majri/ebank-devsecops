# Analyse des menaces (STRIDE)

Périmètre : l'application eBank et sa chaîne de développement et de livraison.

## 1. Processus de développement et de livraison

La chaîne ci-dessous est mise en place : pipeline, scans, SBOM et attestation de provenance.

```mermaid
flowchart LR
    subgraph F1["Poste développeur"]
        DEV["Développeur"]
    end
    subgraph F2["GitHub"]
        REPO["Dépôt Git"]
        PR["Pull Request"]
        SEC["GitHub Secrets"]
    end
    subgraph F3["Runner GitHub Actions"]
        BUILD["Build et tests"]
        SCAN["Scans de sécurité"]
        ART["JAR, SBOM, attestation"]
    end
    subgraph F4["Sources externes"]
        MVN["Maven Central"]
        HUB["Docker Hub"]
        ACT["Actions tierces"]
    end
    subgraph F5["Exécution"]
        APP["Conteneur eBank et H2"]
        USER["Client de l'API"]
    end

    DEV -->|git push| REPO --> PR --> BUILD --> SCAN --> ART
    SEC --> BUILD
    MVN --> BUILD
    ACT --> BUILD
    HUB --> APP
    ART --> APP
    USER -->|HTTP| APP
```

## 2. Actifs sensibles

| Actif | Propriété à protéger |
| --- | --- |
| Code source et historique Git | Intégrité |
| Workflows CI/CD | Intégrité |
| Secrets et jetons (GITHUB_TOKEN, comptes développeurs) | Confidentialité |
| Dépendances et image de base | Intégrité |
| JAR et image Docker | Intégrité, provenance |
| Données des comptes bancaires | Confidentialité, intégrité, disponibilité |

## 3. Frontières de confiance

| Frontière | Passage |
| --- | --- |
| FC1 | Poste développeur vers GitHub |
| FC2 | Pull Request (contenu non vérifié) vers la branche `main` |
| FC3 | Sources externes vers l'environnement de construction |
| FC4 | Runner vers l'artefact livré |
| FC5 | Client HTTP vers l'application |

## 4. Surfaces d'attaque (état initial)

- Comptes GitHub des collaboratrices et droits d'écriture sur le dépôt
- Fichiers de workflow et actions tierces
- Dépendances Maven et Maven Wrapper (téléchargement de Maven)
- Image de base `eclipse-temurin:17-jdk` (tag mutable), conteneur exécuté en root
- `COPY . .` sans `.dockerignore` : le dossier `.git` entre dans l'image
- API REST `/api/bankAccounts` sans authentification
- Endpoints automatiques Spring Data REST `/bankAccounts`
- GraphQL `/graphql` et `/graphiql`
- Console H2 `/h2-console` et Swagger UI

## 5. Matrice des menaces

Probabilité (P) et impact (I) de 1 (faible) à 3 (fort). Risque = P x I.

| ID | STRIDE | Composant | Menace | P | I | Risque | Contrôle |
| --- | --- | --- | --- | --- | --- | --- | --- |
| M01 | Tampering | API | `PUT` accepte l'entité et un solde négatif | 3 | 3 | 9 | DTO et validation |
| M02 | Elevation of privilege | API | Aucune authentification : tout client peut créer, modifier, supprimer | 3 | 3 | 9 | Authentification (piste d'amélioration) |
| M03 | Tampering | API | `/bankAccounts` contourne la couche service | 3 | 3 | 9 | Restreindre Spring Data REST |
| M04 | Information disclosure | Application | Console H2, GraphiQL et Swagger exposés | 3 | 2 | 6 | Désactiver hors développement |
| M05 | Tampering | Dépôt Git | Modification non autorisée du code source | 2 | 3 | 6 | Protection de `main`, revue de PR |
| M06 | Tampering | Dépendances | Dépendance vulnérable ou malveillante | 2 | 3 | 6 | Trivy, SBOM |
| M07 | Information disclosure | Secrets | Secret commité ou affiché dans les journaux | 2 | 3 | 6 | Gitleaks, GitHub Secrets |
| M08 | Elevation of privilege | Pipeline | Jeton trop permissif (`write-all`, `contents: write` inutile) ou code d'une PR exécuté avec des droits (`pull_request_target`) | 2 | 3 | 6 | `permissions: contents: read` par défaut, `id-token: write` limité au job d'attestation, événement `pull_request` |
| M09 | Tampering | Pipeline | Action tierce ou composant non fiable | 2 | 3 | 6 | Actions épinglées par SHA |
| M10 | Elevation of privilege | Image Docker | Conteneur en root, image surdimensionnée | 2 | 2 | 4 | Multi-étapes, utilisateur non root |
| M11 | Spoofing | Artefact | Substitution du JAR livré | 1 | 3 | 3 | Attestation de provenance |
| M12 | Spoofing | Artefact | Aucune vérification de provenance | 2 | 2 | 4 | `gh attestation verify` avant livraison |
| M13 | Repudiation | Application | Opérations bancaires non journalisées | 2 | 2 | 4 | Journalisation des opérations |
| M14 | Denial of service | API | Requêtes illimitées qui saturent la base en mémoire | 2 | 2 | 4 | Limitation de débit, pagination |
| M15 | Tampering, Information disclosure | Code source | Injection SQL ou JPQL par une requête concaténée ajoutée au code | 1 | 3 | 3 | Requêtes paramétrées, Semgrep bloquant |
| M16 | Spoofing | Dépôt et pipeline | Usage d'un jeton volé ou d'un compte développeur compromis | 2 | 3 | 6 | Double authentification, jetons limités et révocables, Gitleaks |
| M17 | Tampering | Livraison | Régression d'une règle métier livrée sans être détectée | 2 | 3 | 6 | Tests obligatoires avant fusion et génération du JAR |

## 6. Contrôles de sécurité prioritaires

1. Protéger `main`, imposer la revue par Pull Request et la double authentification (M05, M16).
2. Limiter les permissions du pipeline et épingler les actions (M08, M09).
3. Analyser le code (Semgrep) et les secrets (Gitleaks) avec blocage (M07, M15).
4. Bloquer la fusion et la génération du JAR si un test échoue (M17).
5. Valider le solde à la modification et ne plus exposer les repositories (M01, M03).
6. Analyser les dépendances et l'image, produire le SBOM (M06, M10).
7. Attester et vérifier la provenance de l'artefact (M11, M12).

## 7. État après correction

### Risques corrigés

| ID | Correction | Preuve |
| --- | --- | --- |
| M01 | `PUT` refuse un solde négatif (400) | Test `rejectsNegativeBalanceOnUpdate` |
| M03 | Repositories comptes et clients non exposés par Spring Data REST | Test `repositoriesAreNotExposed` |

### Menaces couvertes par la chaîne

| ID | Contrôle en place |
| --- | --- |
| M05 | `main` protégée : Pull Request et checks obligatoires (aucune approbation exigée) |
| M06 | Trivy et SBOM |
| M07 | Gitleaks bloquant |
| M08 | Moindre privilège, événement `pull_request`, règle Semgrep |
| M09 | Actions épinglées par SHA, règle Semgrep |
| M10 | Image multi-étapes, utilisateur non root, scan Docker |
| M11, M12 | Attestation de provenance et vérification avec `gh attestation verify` |
| M15 | Semgrep bloquant |
| M16 | Gitleaks bloquant (couverture partielle) |
| M17 | Tests exécutés avant la fusion |

### Pistes d'amélioration

Sur les 17 menaces, 13 sont corrigées ou couvertes par un contrôle, dont certaines partiellement. Les 4 restantes concernent l'application elle-même.

L'application est une version de démonstration, non destinée à être exposée publiquement. Avant une mise en production, nous prévoyons :

| ID | Amélioration |
| --- | --- |
| M02 | Ajouter l'authentification et la gestion des rôles (Spring Security) |
| M04 | Désactiver Swagger, GraphiQL et la console H2 en production |
| M13 | Journaliser les créations, modifications et suppressions |
| M14 | Ajouter la pagination et la limitation de débit |