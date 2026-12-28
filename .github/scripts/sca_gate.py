"""Vérifie le périmètre Maven et applique le seuil aux deux sorties Trivy."""

import json
import sys
from collections import Counter
from pathlib import Path


def inspect_report(path, kind):
    results = json.loads(path.read_bytes())["Results"]
    packages = {
        (pkg["Name"], pkg["Version"])
        for result in results if result["Type"] == kind
        for pkg in result["Packages"]
    }
    if not any(name == "org.springframework.boot:spring-boot" for name, _ in packages):
        raise ValueError(f"{path}: dépendances Spring Boot absentes")
    counts = Counter()
    for result in results:
        for issue in result.get("Vulnerabilities", []):
            severity = issue["Severity"]
            counts[severity] += 1
            print(severity, issue["VulnerabilityID"], issue["PkgName"],
                  issue["InstalledVersion"], issue.get("FixedVersion") or "sans correctif indiqué")
    blocked = sum(n for level, n in counts.items() if level not in {"LOW", "MEDIUM"})
    print(f"{path.name}: {len(packages)} paquets, {dict(counts)}, {blocked} bloquantes")
    return packages, blocked


def gate(directory):
    _, pom_blocked = inspect_report(directory / "trivy.json", "pom")
    scanned, inventory_blocked = inspect_report(directory / "complet.json", "jar")
    components = json.loads((directory / "bom.json").read_bytes())["components"]
    expected = {(c["group"] + ":" + c["name"], c["version"]) for c in components}
    if not expected or expected - scanned:
        raise ValueError(f"Inventaire vide ou incomplet : {sorted(expected - scanned)}")
    return int(bool(pom_blocked or inventory_blocked))


if __name__ == "__main__":
    sys.exit(gate(Path(sys.argv[1])))
