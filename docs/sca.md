# Priorisation SCA

[Matrice initiale](sca-initial.csv) au commit `5409555`. Trivy 0.77.0,
base du 27 décembre 2026, analyse de pom.xml avec --include-dev-deps.
98 couples module/CVE, 97 identifiants distincts. CVE-2024-38820 touche
deux modules. Les titres et versions corrigées proviennent de Trivy, sauf
[CVE-2026-59414](https://spring.io/security/cve-2026-59414/) pour laquelle
Spring confirme un correctif absent du champ FixedVersion.

Le score retenu est le maximum disponible parmi les sources CVSS 3 et 4
de chaque alerte. Le vecteur indique la version et les impacts potentiels
sur la confidentialité, l'intégrité et la disponibilité. Ce maximum sert
au tri prudent, les deux échelles ne sont pas strictement équivalentes.

Les entrées HTTP, JSON, GraphQL et Data REST du service sur le port 8081
sont potentiellement accessibles sans authentification. Une exposition
Internet et une exploitation effective restent à établir. Les prérequis
signalés comme non observés sont absents des sources ou de la configuration
versionnée. Vérifier aussi la configuration de déploiement.

| Ordre | Alertes | Critères et traitement |
| --- | ---: | --- |
| P1 | 22 | Surface exposée, réseau sans privilège (AV:N/PR:N), aucun prérequis manquant identifié et score ≥ 7 ou gravité HIGH/CRITICAL. Traiter en premier les risques de compromission et de déni de service. |
| P2 | 59 | Autres alertes graves ou de score ≥ 7, ou accès réseau sans privilège plausible sur la surface exposée. Corriger avec le même ensemble de dépendances et vérifier les prérequis. |
| P3 | 17 | Autres chemins indirects ou conditionnels. Intégrer les correctifs compatibles et suivre les résidus. |

Un correctif est documenté pour chaque ligne. Préférer les versions
coordonnées par le parent Maven. En cas d'absence future de correctif,
conserver la priorité, examiner les mesures compensatoires et suivre l'avis
éditeur. Aucune priorité ne dispense du contrôle CI.

## Politique du job SCA Trivy

Le gate échoue dès une alerte HIGH, CRITICAL ou de gravité inconnue,
avec ou sans correctif. LOW et MEDIUM restent visibles dans les JSON.
Les deux scans utilisent la même base et sont évalués séparément pour
éviter de sommer les alertes communes. Une erreur de scan, un JSON absent,
un résultat sans Spring Boot ou un composant CycloneDX absent de l'analyse
complémentaire entraîne aussi un échec. Les résultats disponibles sont
archivés pendant 30 jours même en cas de blocage.

Le lecteur POM de Trivy 0.77.0 omet les dépendances Maven de test et
Lombok dans ce projet malgré --include-dev-deps. La seconde analyse
contrôle donc les coordonnées et versions résolues par Maven, tests inclus.
Seul le scan POM sert à la comparaison historique.
