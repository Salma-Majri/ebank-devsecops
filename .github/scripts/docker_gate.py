"""Contrôle bloquant des résultats Trivy et de l'identité Docker."""

import json
import sys
from collections import Counter
from pathlib import Path


def evaluate(report, config, user):
    errors = []
    meta = report["Metadata"]
    if report["ArtifactType"] != "container_image" or not meta["ImageID"]:
        errors.append("Rapport image invalide")
    if user != "10001:10001" or user != meta["User"]:
        errors.append(f"Utilisateur root, absent ou non conforme : {user!r}, attendu 10001:10001")
    if meta["OS"].get("EOSL") or meta["OS"]["Family"] != "alpine":
        errors.append("Système hors support ou hors politique Alpine")

    results = report["Results"]
    if not any(r["Class"] == "os-pkgs" and r.get("Packages") for r in results):
        errors.append("Inventaire système absent")
    if not any(p["Name"] == "org.springframework.boot:spring-boot"
               for r in results if r.get("Type") == "jar" for p in r.get("Packages", [])):
        errors.append("Inventaire Spring Boot absent")

    counts = Counter()
    for result in results:
        for issue in result.get("Vulnerabilities", []):
            severity = issue["Severity"]
            counts[severity] += 1
            if severity not in {"LOW", "MEDIUM"}:
                errors.append(f"{severity} {issue['VulnerabilityID']} {issue['PkgName']}")
        for secret in result.get("Secrets", []):
            errors.append(f"Secret détecté : {secret['RuleID']}")

    checks = [r for r in config["Results"] if r.get("Type") == "dockerfile"]
    if len(checks) != 1 or not checks[0]["MisconfSummary"]["Successes"]:
        errors.append("Analyse Dockerfile absente ou vide")
    for result in checks:
        issues = result.get("Misconfigurations", [])
        if result["MisconfSummary"]["Failures"] != len(issues):
            errors.append("Résultats Dockerfile incomplets")
        for issue in issues:
            if issue["Severity"] not in {"LOW", "MEDIUM"} or issue["ID"] == "DS-0002":
                errors.append(f"Dockerfile : {issue['ID']} {issue['Title']}")
    print(f"Docker : utilisateur {user!r}, CVE par gravité {dict(counts)}")
    return errors


def main(directory):
    report = json.loads((directory / "trivy.json").read_bytes())
    config = json.loads((directory / "dockerfile.json").read_bytes())
    user = (directory / "user.txt").read_text(encoding="utf-8").strip()
    errors = evaluate(report, config, user)
    for error in errors:
        print("REFUS", error)
    print(f"Docker : {len(errors)} motifs bloquants")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
