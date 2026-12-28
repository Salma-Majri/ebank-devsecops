"""Vérifier le bundle GitHub et tester le rejet d'une copie modifiée, sans exécuter le JAR."""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as jar:
        for block in iter(lambda: jar.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def verify():
    evidence = Path("proof")
    evidence.mkdir(exist_ok=True)
    repo = os.environ["GITHUB_REPOSITORY"]
    ref = os.environ["GITHUB_REF"]
    commit = os.environ["GITHUB_SHA"]
    workflow = f"{repo}/.github/workflows/supply-chain.yml"
    identity = f"https://github.com/{workflow}@{ref}"
    jar, = Path("target").glob("*.jar")
    sha = digest(jar)
    if Path("signature/jar.sha256").read_text().split() != [sha, jar.as_posix()]:
        raise ValueError("Empreinte ou nom différent de la référence Syft")
    if Path("signature/commit.txt").read_text().strip() != commit:
        raise ValueError("Commit inattendu")

    def check(path, label):
        command = [
            "gh", "attestation", "verify", str(path), "--repo", repo,
            "--bundle", "signature/bundle.jsonl", "--cert-identity", identity,
            "--cert-oidc-issuer", "https://token.actions.githubusercontent.com",
            "--source-digest", commit, "--source-ref", ref,
            "--predicate-type", "https://slsa.dev/provenance/v1",
            "--deny-self-hosted-runners", "--format", "json",
        ]
        result = subprocess.run(command, capture_output=True, timeout=90)
        (evidence / f"{label}.log").write_bytes(result.stderr)
        if result.stdout:
            (evidence / f"{label}.json").write_bytes(result.stdout)
        if label == "modified":
            if result.returncode != 1:
                raise ValueError(f"Refus attendu, code CLI reçu : {result.returncode}")
            return
        if result.returncode:
            raise RuntimeError(result.stderr.decode(errors="replace"))
        statements = [entry["verificationResult"]["statement"] for entry in json.loads(result.stdout)]
        if not any(subject["digest"].get("sha256") == sha and Path(subject["name"]).name == jar.name
                   for statement in statements for subject in statement["subject"]):
            raise ValueError("Le sujet signé ne correspond pas au JAR")

    check(jar, "verified")
    with tempfile.TemporaryDirectory() as tmp:
        modified = Path(tmp) / jar.name
        shutil.copyfile(jar, modified)
        with modified.open("ab") as copy:
            copy.write(b"\x00")
        changed = digest(modified)
        if changed == sha:
            raise ValueError("Copie inchangée")
        check(modified, "modified")
    # Contrôle positif après le refus pour détecter une panne persistante de gh.
    check(jar, "rechecked")
    summary = (f"Dépôt : {repo}\nIdentité : {identity}\nCommit : {commit}\n"
               f"JAR : {jar.name}\nSHA-256 : {sha}\nCopie modifiée : {changed}\n"
               "Original vérifié deux fois, copie modifiée refusée (code 1).\n")
    (evidence / "verification.txt").write_text(summary, encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    verify()
