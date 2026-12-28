"""Rapproche les JAR embarqués, l'arbre Maven et le CycloneDX brut de Syft."""

import csv
import json
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile


def dependencies(node, depth=1):
    for child in node.get("children", []):
        yield child, depth
        yield from dependencies(child, depth + 1)


def inventory(directory, jar):
    tree = json.loads((directory / "maven.json").read_bytes())
    bom = json.loads((directory / "syft.cdx.json").read_bytes())
    if bom["bomFormat"] != "CycloneDX":
        raise ValueError("Format inattendu")
    with ZipFile(jar) as archive:
        libs = {p.split("/")[-1] for p in archive.namelist()
                if p.startswith("BOOT-INF/lib/") and p.endswith(".jar")}
    if not libs:
        raise ValueError("JAR Spring Boot vide")

    # Un nom ambigu ne permet pas d'attribuer un groupe Maven fiable.
    by_file = {}
    rows = []
    for dep, depth in dependencies(tree):
        name, version = dep["artifactId"], dep["version"]
        classifier = dep.get("classifier")
        filename = f"{name}-{version}" + (f"-{classifier}" if classifier else "") + ".jar"
        kind = "directe" if depth == 1 else "transitive"
        rows.append([kind, dep["scope"], dep["groupId"], name, version, filename in libs])
        if filename in libs:
            if filename in by_file:
                raise ValueError(f"Correspondance ambiguë : {filename}")
            by_file[filename] = dep
    with (directory / "dependances.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["relation", "portee", "groupe", "module", "version", "embarque"])
        writer.writerows(sorted(rows))

    seen, changes = set(), {}
    for component in bom["components"]:
        path = next((p["value"] for p in component.get("properties", [])
                     if p["name"] == "syft:metadata:virtualPath"), "")
        filename = path.partition(":BOOT-INF/lib/")[2]
        if filename not in libs:
            continue  # Racine, fichiers et bibliothèques internes à un autre JAR
        seen.add(filename)
        dep = by_file.get(filename)
        if not dep:
            continue  # Par exemple, spring-boot-jarmode-tools ajouté au packaging
        if (component["name"], component["version"]) != (dep["artifactId"], dep["version"]):
            raise ValueError(f"Version ou module incohérent : {filename}")
        purl = f'pkg:maven/{dep["groupId"]}/{dep["artifactId"]}@{dep["version"]}'
        if component["purl"] != purl:
            changes[filename] = [component["purl"], purl]
            component.update(group=dep["groupId"], purl=purl)
    if libs - seen:
        raise ValueError(f"Bibliothèques absentes de Syft : {sorted(libs - seen)}")
    # Conserver les bom-ref d'origine pour préserver les liens CycloneDX.
    (directory / "rapprochement.json").write_text(json.dumps({
        "hors_arbre": sorted(libs - by_file.keys()), "purl_avant_apres": changes
    }, indent=2), encoding="utf-8")
    bom["version"] = bom.get("version", 1) + 1
    (directory / "maven-syft.cdx.json").write_text(json.dumps(bom, indent=2), encoding="utf-8")
    counts = Counter(row[0] for row in rows)
    print(f"SBOM : {len(bom['components'])} composants, {len(seen)}/{len(libs)} JAR détectés")
    print(f"SBOM : Maven {dict(counts)}, {len(changes)} identifiants rapprochés")


if __name__ == "__main__":
    inventory(Path(sys.argv[1]), Path(sys.argv[2]))
