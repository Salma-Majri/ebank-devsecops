# Politique du check Docker Security

Le job de `supply-chain.yml` traite les PR vers `main`, les push sur
`main` et les exécutions manuelles. Il ne publie aucune image.

| Contrôle | Motifs de refus |
| --- | --- |
| Avant construction | Les deux instructions FROM doivent correspondre aux références Temurin 17 approuvées dans `docker_bases.py`, avec digest complet. Une base datée dans le futur ou créée depuis plus de 180 jours est refusée. |
| Image finale | Toute CVE HIGH, CRITICAL ou de gravité inconnue bloque, même sans correctif. Toute détection de secret bloque. LOW et MEDIUM restent visibles. |
| Dockerfile | DS-0002 ou une configuration HIGH, CRITICAL ou de gravité inconnue bloque. |
| Système et couverture | Refus si Trivy indique une fin de support, si le système diffère d'Alpine, si un scan échoue ou si l'inventaire système ou Spring Boot manque. |
| Identité | Docker et Trivy doivent indiquer 10001:10001. Après ces contrôles, seule la commande id est exécutée sans réseau, sans capacités et en lecture seule. Son UID doit être 10001. |

Les 180 jours constituent une limite de réexamen du projet. L'âge de
création de la base ne garantit ni le support de la distribution ni
l'absence de CVE. Lors du renouvellement, vérifier la maintenance et les
digests officiels puis actualiser ensemble le Dockerfile et la liste
approuvée par PR. Rejouer les tests et l'analyse.

## Exceptions et preuves

Aucune dérogation active. Examiner les faux positifs dans le fichier
source sans divulguer la valeur détectée. Pour toute demande de dérogation,
consigner dans une PR la règle, la version, le périmètre, la justification,
la mesure compensatoire, le responsable et la date d'expiration. Le refus
reste actif tant que le changement n'a pas été revu et testé.

L'artefact `docker-security` conserve pendant 30 jours les journaux et
résultats disponibles, y compris après refus. Un refus de base intervient
avant la création de l'image. Dans ce cas, consulter `bases.log`.
Les détails sensibles des secrets et la configuration brute de l'image
restent exclus de l'artefact. Les identifiants de règles et les lignes
concernées restent disponibles.
