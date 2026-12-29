"""Run with: python3 -m unittest discover -s tools/test -p test_download_stats.py"""
import http.client
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
import urllib.error
from unittest.mock import call, patch

SPEC = importlib.util.spec_from_file_location("download_stats", Path(__file__).resolve().parents[1] / "download-stats.py")
stats = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(stats)
URL = "https://api.github.com/repos/example/app/releases"


def response(value):
    return io.BytesIO(json.dumps(value).encode())


def release(tag, count=7, draft=False):
    return {"tag_name": tag, "draft": draft, "published_at": "2026-01-01T00:00:00Z",
            "assets": [{"name": "app.zip", "download_count": count},
                       {"name": "SHA256SUMS.txt", "download_count": 99}]}


class InterruptedResponse(io.BytesIO):
    def read(self, *args):
        raise http.client.IncompleteRead(b"partial", 100)


class RequestTests(unittest.TestCase):
    def assert_recovers(self, first):
        with patch.object(stats.urllib.request, "urlopen", side_effect=[first, response([1])]) as opened, \
                patch.object(stats.time, "sleep") as sleep, patch.object(stats.sys, "stderr", io.StringIO()):
            self.assertEqual(stats.get(URL), [1])
        self.assertEqual(opened.call_count, 2)
        sleep.assert_called_once_with(1)

    def test_incomplete_body_retries_entire_request(self):
        self.assert_recovers(InterruptedResponse())

    def test_transient_network_errors_retry(self):
        for error in (urllib.error.URLError("reset"), TimeoutError("timed out"), ConnectionResetError("reset")):
            with self.subTest(error=type(error).__name__):
                self.assert_recovers(error)

    def test_truncated_json_retries(self):
        self.assert_recovers(io.BytesIO(b'[{"tag":'))

    def test_transient_http_errors_retry(self):
        for code in (408, 429, 500, 502, 503, 504):
            with self.subTest(code=code):
                self.assert_recovers(urllib.error.HTTPError(URL, code, "temporary", {}, io.BytesIO()))

    def test_permanent_http_errors_fail_immediately(self):
        for code in (401, 403, 404):
            with self.subTest(code=code), \
                    patch.object(stats.urllib.request, "urlopen", side_effect=urllib.error.HTTPError(URL, code, "denied", {}, io.BytesIO())) as opened, \
                    patch.object(stats.time, "sleep") as sleep:
                with self.assertRaisesRegex(SystemExit, f"HTTP {code}"):
                    stats.get(URL)
                self.assertEqual(opened.call_count, 1)
                sleep.assert_not_called()

    def test_repeated_interruption_has_bounded_retries(self):
        with patch.object(stats.urllib.request, "urlopen", side_effect=http.client.IncompleteRead(b"x", 100)) as opened, \
                patch.object(stats.time, "sleep") as sleep, patch.object(stats.sys, "stderr", io.StringIO()):
            with self.assertRaisesRegex(SystemExit, "failed after 4 attempts: IncompleteRead"):
                stats.get(URL)
        self.assertEqual(opened.call_count, 4)
        self.assertEqual(sleep.call_args_list, [call(1), call(2), call(4)])

    def test_request_keeps_token_header_and_timeout(self):
        with patch.object(stats.urllib.request, "urlopen", return_value=response([])) as opened:
            self.assertEqual(stats.get(URL, "test-token"), [])
        request = opened.call_args.args[0]
        self.assertEqual(request.get_header("Authorization"), "Bearer test-token")
        self.assertEqual(opened.call_args.kwargs["timeout"], 60)


class PaginationTests(unittest.TestCase):
    def test_small_pages_keep_assets_and_skip_drafts_and_checksums(self):
        with patch.object(stats, "get", side_effect=[[release("v1"), release("draft", draft=True)], [release("v2", 9)], []]) as get:
            files = stats.release_files("test-token")
        self.assertEqual(files, {"v1/app.zip": (7, "2026-01-01T00:00:00Z"),
                                 "v2/app.zip": (9, "2026-01-01T00:00:00Z")})
        self.assertEqual(get.call_args_list, [call(f"https://api.github.com/repos/{stats.REPO}/releases?per_page=20&page={page}", "test-token")
                                              for page in (1, 2, 3)])

    def test_empty_repository(self):
        with patch.object(stats, "get", return_value=[]):
            self.assertEqual(stats.release_files(None), {})

    def test_later_page_failure_preserves_saved_state(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / name for name in ("counts.json", "history.json")]
            originals = [b'{"v1/app.zip": 3}\n', b'{"days": {}, "before": {}}\n']
            for path, content in zip(paths, originals):
                path.write_bytes(content)
            with patch.object(stats, "get", side_effect=[[release("v1")], SystemExit("page 2 failed")]), \
                    patch.object(stats.sys, "argv", ["download-stats.py", "--dir", directory]):
                with self.assertRaisesRegex(SystemExit, "page 2 failed"):
                    stats.main()
            self.assertEqual([path.read_bytes() for path in paths], originals)


if __name__ == "__main__":
    unittest.main()
