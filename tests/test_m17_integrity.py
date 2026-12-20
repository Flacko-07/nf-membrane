"""Offline integrity tests for M17 download validation (not scientific tests)."""
from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from research.m17.build_m17_database import store_verified_download, validate_download


class DownloadIntegrityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.payload = b"licensed evidence fixture\n"
        self.md5 = hashlib.md5(self.payload).hexdigest()

    def test_expected_size_and_md5_return_both_hashes(self) -> None:
        md5, sha = validate_download(self.payload, self.md5, len(self.payload))
        self.assertEqual(md5, self.md5)
        self.assertEqual(sha, hashlib.sha256(self.payload).hexdigest())

    def test_rejects_changed_content(self) -> None:
        with self.assertRaises(ValueError):
            validate_download(self.payload + b"changed", self.md5, len(self.payload))

    def test_verified_new_download_is_written(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td) / "evidence.bin"
            saved, _, _, status = store_verified_download(dest, self.payload, self.md5, len(self.payload))
            self.assertEqual(saved, self.payload)
            self.assertEqual(dest.read_bytes(), self.payload)
            self.assertEqual(status, "DOWNLOAD_AND_HASH_VERIFY_PASS")

    def test_matching_existing_file_is_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td) / "evidence.bin"
            dest.write_bytes(self.payload)
            saved, _, _, status = store_verified_download(dest, b"new bytes", self.md5, len(self.payload))
            self.assertEqual(saved, self.payload)
            self.assertEqual(dest.read_bytes(), self.payload)
            self.assertEqual(status, "EXISTING_FILE_HASH_VERIFY_PASS")

    def test_corrupt_existing_file_is_not_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td) / "evidence.bin"
            dest.write_bytes(b"original corrupt bytes")
            with self.assertRaises(RuntimeError):
                store_verified_download(dest, self.payload, self.md5, len(self.payload))
            self.assertEqual(dest.read_bytes(), b"original corrupt bytes")


if __name__ == "__main__":
    unittest.main()
