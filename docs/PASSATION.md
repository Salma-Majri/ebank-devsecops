# Passation du lot A vers le lot B

## Lancer l'application et les tests

Prérequis : Java 17, Git, Docker.

```bash
./mvnw test
./mvnw spring-boot:run
docker build -t ebank .
docker run --rm -p 8081:8081 ebank
```

L'application écoute sur le port 8081. Sous Windows, remplacer `./mvnw` par `.\mvnw.cmd`. Swagger UI : http://localhost:8081/swagger-ui.html

## Ce qui est en place

| Élément | Emplacement |
| --- | --- |
| Analyse des menaces | `docs/analyse-menaces.md` |
| Pipeline (`build`, `sast`, `secrets`) | `.github/workflows/ci-security.yml` |
| Règles Semgrep locales | `.semgrep/` |
| Protection de `main` | Ruleset `protect-main` : Pull Request et checks `build`, `sast`, `secrets` obligatoires |
| Scénarios S1 à S4 | Pull Requests de test fermées sans fusion |

## Règles à respecter

- Travailler sur une branche et passer par une Pull Request.
- Ajouter le lot B dans `.github/workflows/supply-chain.yml`.
- Épingler chaque action par son SHA complet.
- Ne pas utiliser `permissions: write-all`. Accorder les droits un par un, par job.
- Ne jamais commiter de secret, même fictif, sur `main`.
- Ne fusionner dans `main` aucun code ni image vulnérable : les scénarios S5 à S8 restent sur des branches de test, via des Pull Requests fermées sans fusion, et ne sont jamais déployés.

## Permissions de l'attestation

Le `permissions: contents: read` global reste en place. Seul le job d'attestation de `supply-chain.yml` reçoit des droits supplémentaires. Un bloc `permissions` de job remplace le bloc global : `contents: read` doit donc y être répété.

```yaml
permissions:
  contents: read

jobs:
  attestation:
    permissions:
      contents: read
      id-token: write
      attestations: write
```

## À faire (lot B)

- Analyse des dépendances (Trivy) et gate
- SBOM CycloneDX (Syft)
- Sécurité de l'image Docker et gate
- Attestation de provenance et gate
- Scénarios S5 à S8
- Ajouter les nouveaux checks au ruleset `protect-main`

## Points connus, laissés volontairement

- `Dockerfile` initial : JDK complet, utilisateur root, tag d'image mutable, pas de `.dockerignore`
- Spring Boot 3.2.5
- Aucune authentification, console H2 activée