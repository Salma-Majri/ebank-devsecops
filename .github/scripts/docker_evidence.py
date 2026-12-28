"""Conserver les détections sans publier les valeurs de secrets ou l'historique des couches."""

import json
import sys
from pathlib import Path


def redact(report):
    meta = report["Metadata"]
    config = meta["ImageConfig"]["config"]
    user = config.get("User", "")
    report["Metadata"] = {"OS": meta["OS"], "ImageID": meta["ImageID"], "User": user}
    for result in report["Results"]:
        for secret in result.get("Secrets", []):
            for key in set(secret) - {"RuleID", "Severity", "Title", "StartLine", "EndLine"}:
                del secret[key]
    return report


if __name__ == "__main__":
    data = redact(json.loads(Path(sys.argv[1]).read_bytes()))
    Path(sys.argv[2]).write_text(json.dumps(data, indent=2), encoding="utf-8")
