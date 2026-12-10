from pathlib import Path
import tempfile
import unittest
from audit import inventory, write_report

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
    def test_duplicates(self):
        for name in ["a.txt", "b.txt"]: (self.root/name).write_text("same")
        (self.root/"c.txt").write_text("different")
        rows = inventory(self.root)
        self.assertEqual([r["duplicate"] for r in rows], [True, True, False])
    def test_excludes_hidden_and_output(self):
        (self.root/".secret").write_text("hidden")
        output = self.root/"manifest.csv"
        output.write_text("old")
        self.assertEqual(inventory(self.root, output), [])
    def test_empty_report(self):
        output = self.root/"report.csv"
        write_report([], output)
        self.assertEqual(output.read_text().strip(), "path,bytes,sha256,duplicate")
    def test_cannot_overwrite(self):
        output = self.root/"report.csv"
        output.write_text("existing")
        with self.assertRaises(FileExistsError): write_report([], output)
        self.assertEqual(output.read_text(), "existing")

if __name__ == "__main__": unittest.main()
