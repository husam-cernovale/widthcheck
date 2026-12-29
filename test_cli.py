from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class TestCLI(unittest.TestCase):
    def run_file(self, data, status, message, *args):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.csv"
            if data is not None:
                path.write_bytes(data)
            proc = subprocess.run([sys.executable, "widthcheck.py", *args, path],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, status, proc.stderr)
            self.assertIn(message, proc.stderr if status == 2 else proc.stdout)
            return proc.stdout

    def test_valid(self):
        self.run_file(b'\xef\xbb\xbfa,b\r\n"1,2","3\r\n4"\r\n', 0, "mismatches: 0")

    def test_short(self):
        self.run_file(Path("demo.csv").read_bytes(), 1, "record 3 lines 3-3: expected 3, got 2")

    def test_long(self):
        self.run_file(b'a,b\nx,1,2\ny,3,4', 1, "mismatches: 2")

    def test_lines(self):
        self.run_file(b'a,b\n"1\n2"\n\n', 1, "record 3 lines 4-4: expected 2, got 0")

    def test_errors(self):
        for data in [None, b'', b'\n', b'a\n\xff', b'a\n"oops']:
            with self.subTest(data=data):
                self.run_file(data, 2, "check incomplete")

    def test_cap(self):
        out = self.run_file(b'a\n' + b'x,y\n'*21, 1, "mismatches: 21")
        self.assertEqual(out.count("record "), 20)

    def test_headers(self):
        for data in [b'a,b', b'a,a\n1,2', b',b\nx,y', b'a,b\nc,d\n1,2']:
            self.run_file(data, 0, "mismatches: 0")

    def test_field(self):
        self.run_file(b'a\n'+b'x'*131072, 0, "mismatches: 0")
        self.run_file(b'a\n'+b'x'*131073, 2, "field larger")

    def test_record(self):
        chunk = b'x'*131071
        row = b','.join([chunk]*8)+b'\n'
        self.run_file(row*2, 0, "mismatches: 0")
        self.run_file(b'x'+row, 2, "record exceeds")
        self.run_file(b','.join([chunk]*7)+b',"'+b'y\n'*65536+b'"', 2, "record exceeds")

    def test_diagnostics(self):
        out = self.run_file(b'a,b\nprivatevalue', 1, "got 1")
        self.assertNotIn("privatevalue", out)
        self.run_file(b'a,b\n"foo"x,1', 2, "check incomplete")
        self.run_file(b'a,b\ninvalid\n"bad', 2, "check incomplete")

    def test_truncated_export(self):
        data = b'id,price\nA,12\n'
        self.run_file(data, 0, "mismatches: 0")
        self.run_file(data, 1, "mismatches: 2", "--expected-width", "3")

    def test_multiline_header(self):
        out = self.run_file(b'"id\ncode",price\nA,1,2\n', 1,
                            "record 1 lines 1-2: expected 3, got 2",
                            "--expected-width", "3")
        self.assertIn("mismatches: 1", out)

    def test_explicit_boundary(self):
        self.run_file(b'a\n1', 0, "mismatches: 0", "--expected-width", "1")
        for value in ["0", "-1", "2.5", "abc"]:
            self.run_file(b'a', 2, "error:", "--expected-width", value)

    def test_explicit_invalid_input(self):
        for data in [b'', b'\n', b'a,b\n"bad', b'\xff']:
            self.run_file(data, 2, "check incomplete", "--expected-width", "1")
