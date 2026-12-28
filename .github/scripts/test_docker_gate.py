import unittest
from datetime import datetime, timedelta, timezone

from docker_bases import BASES, validate_age, validate_stages
from docker_evidence import redact
from docker_gate import evaluate


class DockerPolicyTests(unittest.TestCase):
    def setUp(self):
        self.user = "10001:10001"
        self.os = {"Family": "alpine"}
        self.image = {
            "ArtifactType": "container_image",
            "Metadata": {"OS": self.os, "ImageID": "test", "User": self.user},
            "Results": [
                {"Class": "os-pkgs", "Packages": [{"Name": "busybox"}]},
                {"Class": "lang-pkgs", "Type": "jar",
                 "Packages": [{"Name": "org.springframework.boot:spring-boot"}]},
            ],
        }
        self.config = {"Results": [{"Type": "dockerfile",
                                     "MisconfSummary": {"Successes": 27, "Failures": 0}}]}

    def errors(self):
        return evaluate(self.image, self.config, self.user)

    def test_approved(self):
        validate_stages(f"FROM {BASES[0]} AS build\nFROM {BASES[1]}")
        self.assertEqual(self.errors(), [])

    def test_old_or_mutable_base(self):
        for ref in ("eclipse-temurin:11-jre", "eclipse-temurin:17-jre-alpine", BASES[1][:-1]):
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                validate_stages(f"FROM {BASES[0]} AS build\nFROM {ref}")

    def test_age_boundary(self):
        now = datetime.now(timezone.utc)
        self.assertEqual(validate_age(now - timedelta(days=180), now), 180)
        for days in (181, -1):
            with self.assertRaises(ValueError):
                validate_age(now - timedelta(days=days), now)

    def test_eol(self):
        self.os["EOSL"] = True
        self.assertTrue(self.errors())

    def test_user(self):
        for user in ("", "root", "0", "0:10001", "10001:0"):
            with self.subTest(user=user):
                self.assertTrue(evaluate(self.image, self.config, user))
        self.image["Metadata"]["User"] = "root"
        self.assertTrue(self.errors())

    def test_severities_without_fix(self):
        for result in self.image["Results"]:
            for level in ("LOW", "MEDIUM", "HIGH", "CRITICAL", "UNKNOWN"):
                with self.subTest(layer=result["Class"], level=level):
                    result["Vulnerabilities"] = [
                        {"Severity": level, "VulnerabilityID": "TEST", "PkgName": "demo"}]
                    self.assertEqual(bool(self.errors()), level not in {"LOW", "MEDIUM"})
            del result["Vulnerabilities"]

    def test_secret_redacted_but_blocked(self):
        self.image["Metadata"]["ImageConfig"] = {"config": {"User": self.user}}
        secret = {"RuleID": "test", "Match": "example", "Code": {}}
        self.image["Results"].append({"Class": "secret", "Secrets": [secret]})
        self.image = redact(self.image)
        self.assertEqual(secret, {"RuleID": "test"})
        self.assertTrue(self.errors())

    def test_missing_packages(self):
        self.image["Results"].pop()
        self.assertTrue(self.errors())

    def test_dockerfile(self):
        result = self.config["Results"][0]
        result["MisconfSummary"]["Failures"] = 1
        self.assertTrue(self.errors())
        result["Misconfigurations"] = [{"ID": "DS-0002", "Title": "root", "Severity": "LOW"}]
        self.assertTrue(self.errors())


if __name__ == "__main__":
    unittest.main()
