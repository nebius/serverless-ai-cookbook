import hashlib
import io
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


INSTALLER = Path(__file__).resolve().parents[1] / "install-z-image-over-ssh.txt"
MODEL = b"small model fixture"
RELATIVE = "diffusion_models/demo.safetensors"
SPEC = (RELATIVE, len(MODEL), hashlib.sha256(MODEL).hexdigest())


class Response(io.BytesIO):
    def __init__(self, data, status=200, headers=None, interrupt=False):
        super().__init__(data)
        self.status = status
        self.headers = headers or {}
        self.interrupt = interrupt

    def read(self, size=-1):
        data = super().read(size)
        if self.interrupt and not data:
            raise ConnectionResetError("interrupted test transfer")
        return data


class InstallerTests(unittest.TestCase):
    def setUp(self):
        shell = INSTALLER.read_text(encoding="utf-8")
        body = shell.split("<<'ZIMAGE_INSTALL_PY'\n", 1)[1]
        code = body.rsplit("\nZIMAGE_INSTALL_PY", 1)[0]
        self.installer = {"__name__": "installer_fixture"}
        exec(compile(code, str(INSTALLER), "exec"), self.installer)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.installer["MODELS"] = Path(directory.name)
        self.target = Path(directory.name) / RELATIVE
        self.partial = self.target.with_name(self.target.name + ".download")
        self.target.parent.mkdir()
        self.installer["time"] = SimpleNamespace(sleep=Mock())

    def mock_downloads(self, *responses):
        return patch.dict(self.installer, urlopen=Mock(side_effect=responses))

    def test_atomically_installs_verified_bytes(self):
        def download(*_args, **_kwargs):
            self.assertFalse(self.target.exists())
            return Response(MODEL)

        with patch.dict(self.installer, urlopen=download):
            self.installer["install"](SPEC)

        self.assertEqual(self.target.read_bytes(), MODEL)
        self.assertFalse(self.partial.exists())

    def test_resumes_an_interrupted_download(self):
        offset = 5
        size = len(MODEL)
        resumed = Response(
            MODEL[offset:], status=206,
            headers={"Content-Range": f"bytes {offset}-{size - 1}/{size}"},
        )
        with self.mock_downloads(Response(MODEL[:offset], interrupt=True), resumed):
            self.installer["install"](SPEC)
            calls = self.installer["urlopen"].call_args_list
            self.assertIsNone(calls[0].args[0].get_header("Range"))
            self.assertEqual(calls[1].args[0].get_header("Range"), f"bytes={offset}-")

        self.assertEqual(self.target.read_bytes(), MODEL)

    def test_restarts_safely_if_server_ignores_range(self):
        self.partial.write_bytes(b"old")
        with self.mock_downloads(Response(MODEL)):
            self.installer["install"](SPEC)
        self.assertEqual(self.target.read_bytes(), MODEL)

    def test_rejects_wrong_range_total(self):
        size = len(MODEL)
        self.partial.write_bytes(MODEL[:5])
        response = Response(
            MODEL[5:], status=206,
            headers={"Content-Range": f"bytes 5-{size - 1}/{size + 1}"},
        )
        with self.mock_downloads(response), self.assertRaisesRegex(RuntimeError, "range"):
            self.installer["install"](SPEC)
        self.assertFalse(self.target.exists())
        self.assertEqual(self.partial.read_bytes(), MODEL[:5])

    def test_recovers_from_a_corrupt_complete_partial(self):
        self.partial.write_bytes(b"x" * len(MODEL))
        with self.mock_downloads(Response(MODEL)):
            self.installer["install"](SPEC)
        self.assertEqual(self.target.read_bytes(), MODEL)

    def test_rejects_a_download_with_the_wrong_checksum(self):
        with self.mock_downloads(Response(b"x" * len(MODEL))):
            with self.assertRaisesRegex(RuntimeError, "validation"):
                self.installer["install"](SPEC)
        self.assertFalse(self.target.exists())
        self.assertFalse(self.partial.exists())

    def test_never_overwrites_an_existing_unexpected_model(self):
        self.target.write_bytes(b"custom weights")
        with self.mock_downloads():
            with self.assertRaisesRegex(RuntimeError, "Existing model"):
                self.installer["install"](SPEC)
            self.installer["urlopen"].assert_not_called()
        self.assertEqual(self.target.read_bytes(), b"custom weights")

    def test_reuses_an_already_verified_model(self):
        self.target.write_bytes(MODEL)
        with self.mock_downloads():
            self.installer["install"](SPEC)
            self.installer["urlopen"].assert_not_called()
