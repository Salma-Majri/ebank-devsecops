import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from sbom_check import check
from sbom_inventory import inventory


class InventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.jar = self.root / "app.jar"
        with ZipFile(self.jar, "w") as archive:
            archive.writestr("BOOT-INF/lib/demo-1.jar", b"")
        self.write("maven.json", {"children": [
            {"groupId": "example", "artifactId": "demo", "version": "1", "scope": "runtime"}
        ]})
        self.component = {
            "type": "library", "name": "demo", "version": "1", "purl": "pkg:maven/demo/demo@1",
            "properties": [{"name": "syft:metadata:virtualPath",
                            "value": "/app.jar:BOOT-INF/lib/demo-1.jar"}],
        }
        self.write("syft.cdx.json", {"bomFormat": "CycloneDX", "components": [self.component]})

    def write(self, filename, obj):
        (self.root / filename).write_text(json.dumps(obj), encoding="utf-8")

    def test_preserve_original(self):
        source = self.root / "syft.cdx.json"
        original = source.read_bytes()
        inventory(self.root, self.jar)
        self.assertEqual(original, source.read_bytes())
        enriched = json.loads((self.root / "maven-syft.cdx.json").read_bytes())
        self.assertEqual(enriched["components"][0]["purl"], "pkg:maven/example/demo@1")

    def test_missing_jar(self):
        with ZipFile(self.jar, "a") as archive:
            archive.writestr("BOOT-INF/lib/extra-2.jar", b"")
        with self.assertRaisesRegex(ValueError, "absentes de Syft"):
            inventory(self.root, self.jar)

    def test_missing_scan(self):
        self.write("trivy-syft.json", {"Results": []})
        with self.assertRaisesRegex(ValueError, "couverture incomplète"):
            check(self.root, "syft")


if __name__ == "__main__":
    unittest.main()
