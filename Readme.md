# eBank : DevSecOps et sécurisation de la chaîne d'approvisionnement logicielle

![Java](https://img.shields.io/badge/Java-17-ED8B00?style=flat-square&logo=openjdk&logoColor=white)
![Spring Boot](https://img.shields.io/badge/Spring_Boot-3.2.5-6DB33F?style=flat-square&logo=springboot&logoColor=white)
![Maven](https://img.shields.io/badge/Maven-Build-C71A36?style=flat-square&logo=apachemaven&logoColor=white)
![H2](https://img.shields.io/badge/H2-Database-09476B?style=flat-square)
![GraphQL](https://img.shields.io/badge/GraphQL-API-E10098?style=flat-square&logo=graphql&logoColor=white)
![Swagger](https://img.shields.io/badge/Swagger-OpenAPI-85EA2D?style=flat-square&logo=swagger&logoColor=black)
![JUnit 5](https://img.shields.io/badge/JUnit-5-25A162?style=flat-square&logo=junit5&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Container-2496ED?style=flat-square&logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-%C3%80_venir-lightgrey?style=flat-square&logo=githubactions&logoColor=white)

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
- Refuser un solde négatif à la création d'un compte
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
docker run --rm -p 8081:8081 ebank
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
| Modélisation des menaces | STRIDE | À faire |
| Pipeline CI/CD | GitHub Actions | À faire |
| Analyse statique (SAST) | Semgrep | À faire |
| Détection des secrets | Gitleaks | À faire |
| Analyse des dépendances et de l'image | Trivy | À faire |
| Inventaire logiciel (SBOM) | Syft, CycloneDX | À faire |
| Provenance des artefacts | GitHub Artifact Attestations | À faire |

