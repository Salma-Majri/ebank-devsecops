"""Contrôler la couverture et les résultats des deux lectures du SBOM."""

import json
import sys
from pathlib import Path

from sca_gate import inspect_report


def check(directory, name):
    bom = json.loads((directory / f"{name}.cdx.json").read_bytes())
    expected = {c["purl"] for c in bom["components"] if c["type"] == "library"}
    path = directory / f"trivy-{name}.json"
    results = json.loads(path.read_bytes())["Results"]
    scanned = {pkg["Identifier"]["PURL"] for r in results for pkg in r["Packages"]}
    if not expected or expected - scanned:
        raise ValueError(f"{name} : couverture incomplète {sorted(expected - scanned)}")
    _, blocked = inspect_report(path, "jar")
    count = sum(len(r.get("Vulnerabilities", [])) for r in results)
    print(f"Trivy SBOM : {name}, {len(expected)} PURL distincts, {count} alertes")
    return blocked


if __name__ == "__main__":
    blocked = [check(Path(sys.argv[1]), name) for name in ("syft", "maven-syft")]
    sys.exit(int(any(blocked)))
