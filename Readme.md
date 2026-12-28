# eBank : DevSecOps et sécurisation de la chaîne d'approvisionnement logicielle

![Java](https://img.shields.io/badge/Java-17-ED8B00?style=flat-square&logo=openjdk&logoColor=white)
![Spring Boot](https://img.shields.io/badge/Spring_Boot-4.2.1-6DB33F?style=flat-square&logo=springboot&logoColor=white)
![Maven](https://img.shields.io/badge/Maven-Build-C71A36?style=flat-square&logo=apachemaven&logoColor=white)
![H2](https://img.shields.io/badge/H2-Database-09476B?style=flat-square)
![GraphQL](https://img.shields.io/badge/GraphQL-API-E10098?style=flat-square&logo=graphql&logoColor=white)
![Swagger](https://img.shields.io/badge/Swagger-OpenAPI-85EA2D?style=flat-square&logo=swagger&logoColor=black)
![JUnit](https://img.shields.io/badge/JUnit-Tests-25A162?style=flat-square&logo=junit5&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Container-2496ED?style=flat-square&logo=docker&logoColor=white)
![CI Security](https://github.com/Salma-Majri/ebank-devsecops/actions/workflows/ci-security.yml/badge.svg)
[![Supply Chain](https://github.com/Salma-Majri/ebank-devsecops/actions/workflows/supply-chain.yml/badge.svg?branch=main)](https://github.com/Salma-Majri/ebank-devsecops/actions/workflows/supply-chain.yml)

**Université Hassan II de Casablanca**
**École Normale Supérieure de l'Enseignement Technique (ENSET) Mohammedia**

| | |
| --- | --- |
| **Filière** | Master Systèmes Distribués et Intelligence Artificielle (SDIA) |
| **Module** | Sécurité des applications |
| **Projet** | Projet de module N° 2 |
| **Réalisé par** | Salma Majri et Fatima Zahra Massane |
| **Encadré par** | Pr. Abdelmajid BOUSSELHAM |
| **Année universitaire** | 2026-2027 |

## Présentation

eBank est une application de gestion de comptes bancaires. Elle sert de support à la mise en place d'un processus DevSecOps : contrôles de sécurité automatisés, sécurisation des dépendances, de l'image Docker et des artefacts logiciels.

## Fonctionnalités

- Créer, consulter, modifier et supprimer des comptes bancaires (API REST)
- Consulter et gérer les comptes via GraphQL
- Refuser un solde négatif à la création et à la modification d'un compte
- Documenter et tester l'API avec Swagger UI

## Installation et exécution

Prérequis : Java 17, Git et Docker (facultatif).

```bash
git clone https://github.com/Salma-Majri/ebank-devsecops.git
cd ebank-devsecops
./mvnw test
./mvnw spring-boot:run
```

Sous Windows, remplacer `./mvnw` par `.\mvnw.cmd`.

Avec Docker :

```bash
docker build -t ebank .
docker run --rm -p 127.0.0.1:8081:8081 ebank
```

## Accès

| Service | URL |
| --- | --- |
| Swagger UI | http://localhost:8081/swagger-ui.html |
| API REST | http://localhost:8081/api/bankAccounts |
| GraphiQL | http://localhost:8081/graphiql |
| Console H2 (JDBC : `jdbc:h2:mem:account-db`, utilisateur `sa`) | http://localhost:8081/h2-console |

## Endpoints REST

| Méthode | Endpoint | Action |
| --- | --- | --- |
| GET | `/api/bankAccounts` | Lister les comptes |
| GET | `/api/bankAccounts/{id}` | Consulter un compte |
| POST | `/api/bankAccounts` | Créer un compte |
| PUT | `/api/bankAccounts/{id}` | Modifier un compte |
| DELETE | `/api/bankAccounts/{id}` | Supprimer un compte |

## Démarche DevSecOps

| Contrôle | Outil | État |
| --- | --- | --- |
| Modélisation des menaces | STRIDE | Fait |
| Pipeline CI/CD | GitHub Actions | Fait |
| Analyse statique (SAST) | Semgrep | Fait |
| Détection des secrets | Gitleaks | Fait |
| Analyse des [dépendances Maven](docs/sca.md) | Trivy | Fait |
| Inventaire logiciel (SBOM) | Syft, CycloneDX | Fait |
| [Durcissement et contrôle de l'image](docs/docker-gates.md) | Docker, Trivy | Fait |
| [Provenance du JAR](docs/verification-jar.md) | GitHub Artifact Attestations, GitHub CLI | Fait |

### Contrôles du pipeline CI

Le workflow [CI Security](.github/workflows/ci-security.yml) s'exécute sur les pull requests vers `main` et les push sur `main`.

| Job GitHub Actions | Contrôle effectué | Scénario de validation |
| --- | --- | --- |
| `build` | Compile, exécute les tests puis construit le JAR. | [S3 · Règle métier cassée](https://github.com/Salma-Majri/ebank-devsecops/pull/7) |
| `sast` | Analyse le code avec Semgrep et bloque les requêtes concaténées, `write-all` et les actions non épinglées. | [S1 · Injection JPQL](https://github.com/Salma-Majri/ebank-devsecops/pull/4), [S4 · Permissions excessives](https://github.com/Salma-Majri/ebank-devsecops/pull/8) (revue manuelle) et [S4 bis · Détection automatique](https://github.com/Salma-Majri/ebank-devsecops/pull/10) |
| `secrets` | Recherche les secrets dans l'historique Git avec Gitleaks. | [S2 · Secret commité](https://github.com/Salma-Majri/ebank-devsecops/pull/6) |

### Contrôles de la chaîne logicielle

Le workflow [Supply Chain](.github/workflows/supply-chain.yml) complète [CI Security](.github/workflows/ci-security.yml) sur les pull requests vers `main` et les push sur `main`.

| Job GitHub Actions | Contrôle effectué | Scénario de validation |
| --- | --- | --- |
| `SCA Trivy` | Refuse les vulnérabilités HIGH, CRITICAL ou de gravité inconnue, même sans correctif disponible. | [S5 · Dépendance vulnérable](https://github.com/Salma-Majri/ebank-devsecops/pull/13) |
| `SBOM Syft` | Génère les inventaires CycloneDX du JAR et des dépendances Maven, puis vérifie leur couverture. | [Tests de couverture](.github/scripts/test_sbom.py) |
| `Docker Security` | Vérifie les bases épinglées, leur âge, les résultats Trivy et l’UID effectif `10001`. | [S6 · Exécution root](https://github.com/Salma-Majri/ebank-devsecops/pull/17) et [S7 · Image ancienne](https://github.com/Salma-Majri/ebank-devsecops/pull/18) |
| `JAR Attestation` | Signe une attestation de provenance associée à l’empreinte SHA-256 du JAR. | [Procédure de vérification](docs/verification-jar.md) |
| `JAR Provenance` | Vérifie l’empreinte, le dépôt, le workflow et le commit, puis confirme le rejet d’une copie modifiée. | [S8 · JAR modifié](https://github.com/Salma-Majri/ebank-devsecops/pull/20) |

### Vérifier un JAR issu de main

Dans [GitHub Actions](https://github.com/Salma-Majri/ebank-devsecops/actions/workflows/supply-chain.yml), sélectionner une exécution réussie sur `main` et relever son commit. Télécharger `jar-syft` et `signature-jar` **depuis cette même exécution**, puis suivre le [guide de vérification avec GitHub CLI](docs/verification-jar.md). Le JAR produit séparément par CI Security peut avoir le même nom et une empreinte différente.