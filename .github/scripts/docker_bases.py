"""Valider les deux bases Temurin avant toute construction du Dockerfile."""

import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path


BASES = (
    "eclipse-temurin:17-jdk@sha256:1d0ac6d98a063ae0e3971141faa815077dbf7a76aff7759fd1123d7256307ca9",
    "eclipse-temurin:17-jre-alpine@sha256:2b4113ae80e31f103b284dd3bc3e008add670cf8555417b5b289fa1128f2f0a3",
)
MAX_AGE = timedelta(days=180)


def validate_stages(source):
    # Politique volontairement limitée aux deux FROM littéraux de ce projet.
    stages = [line.split() for line in source.splitlines()
              if re.match(r"^\s*FROM\b", line, re.IGNORECASE)]
    if len(stages) != 2 or [s[1:] for s in stages] != [[BASES[0], "AS", "build"], [BASES[1]]]:
        raise ValueError(f"Base ancienne, non approuvée ou non épinglée : {stages}")


def validate_age(created, now):
    age = now - created
    if age < timedelta(0) or age > MAX_AGE:
        raise ValueError(f"Date de base hors politique : {created.isoformat()} (maximum 180 jours)")
    return age.days


def main():
    validate_stages(Path("Dockerfile").read_text(encoding="utf-8"))
    for ref in BASES:
        subprocess.run(["docker", "pull", "--quiet", ref], check=True)
        stamp = subprocess.check_output(
            ["docker", "image", "inspect", "--format", "{{.Created}}", ref], text=True
        ).strip()
        days = validate_age(datetime.fromisoformat(stamp.replace("Z", "+00:00")),
                            datetime.now(timezone.utc))
        print(f"Base validée : {ref} créée le {stamp}, âge {days} jours")


if __name__ == "__main__":
    main()
