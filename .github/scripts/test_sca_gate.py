import json
import tempfile
import unittest
from pathlib import Path

from sca_gate import gate


class GateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.component = {"group": "org.springframework.boot", "name": "spring-boot", "version": "1"}
        self.write("bom.json", {"components": [self.component]})
        self.report("pom")
        self.report("jar")

    def write(self, name, data):
        (self.root / name).write_text(json.dumps(data), encoding="utf8")

    def report(self, kind, severity=None):
        pkg = {"Name": "org.springframework.boot:spring-boot", "Version": "1"}
        result = {"Type": kind, "Packages": [pkg]}
        if severity:
            result["Vulnerabilities"] = [{
                "Severity": severity, "VulnerabilityID": "TEST",
                "PkgName": pkg["Name"], "InstalledVersion": pkg["Version"],
            }]
        self.write("trivy.json" if kind == "pom" else "complet.json", {"Results": [result]})

    def test_non_blocking(self):
        self.assertEqual(gate(self.root), 0)
        self.report("pom", "LOW")
        self.report("jar", "MEDIUM")
        self.assertEqual(gate(self.root), 0)

    def test_block_even_without_fix(self):
        for kind in ("pom", "jar"):
            for severity in ("HIGH", "CRITICAL", "UNKNOWN"):
                with self.subTest(kind=kind, severity=severity):
                    self.report(kind, severity)
                    self.assertEqual(gate(self.root), 1)
                    self.report(kind)

    def test_missing_version(self):
        self.component["version"] = "2"
        self.write("bom.json", {"components": [self.component]})
        with self.assertRaises(ValueError):
            gate(self.root)

    def test_empty_scan(self):
        self.write("trivy.json", {"Results": []})
        with self.assertRaises(ValueError):
            gate(self.root)


if __name__ == "__main__":
    unittest.main()
