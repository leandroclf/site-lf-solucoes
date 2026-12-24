"""Deploy decisions: only a verified release may stay up or be restored."""
import contextlib
import io
import subprocess
import unittest
from unittest.mock import patch

import local_runtime as runtime

NEW, OLD = "b" * 40, "a" * 40


class Start(unittest.TestCase):
    def run_start(self, verified, checks, broken_up=(), healthy=True):
        calls = []

        def compose(revision, *args, **_):
            calls.append((revision, args[0]))
            if args[0] == "up" and revision in broken_up:
                raise subprocess.CalledProcessError(1, "docker")

        with patch.object(runtime, "compose", compose), \
                patch.object(runtime, "verified_revision", lambda: verified), \
                patch.object(runtime, "current_port", lambda: 8088), \
                patch.object(runtime, "tag_verified", lambda revision: calls.append((revision, "tag"))), \
                patch.object(runtime, "restore_tag", lambda revision: calls.append((revision, "retag"))), \
                patch.object(runtime, "verify", lambda revision, port: checks[revision]), \
                patch.object(runtime, "healthy", lambda revision, port: healthy), \
                contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            return runtime.start(NEW, 8088), calls

    def test_verified_release_is_recorded(self):
        self.assertEqual(self.run_start(OLD, {NEW: True}), (0, [(NEW, "up"), (NEW, "tag")]))

    def test_rejected_release_gives_way_to_the_last_verified_one(self):
        code, calls = self.run_start(OLD, {NEW: False, OLD: False})
        self.assertEqual((code, calls), (1, [(NEW, "up"), (OLD, "retag"), (OLD, "up")]))

    def test_first_release_is_removed_when_rejected(self):
        self.assertEqual(self.run_start(None, {NEW: False}), (1, [(NEW, "up"), (NEW, "down")]))

    def test_rebuild_of_the_same_commit_restores_the_verified_image(self):
        code, calls = self.run_start(NEW, {NEW: False})
        self.assertEqual((code, calls), (1, [(NEW, "up"), (NEW, "retag"), (NEW, "up")]))

    def test_failed_restore_leaves_nothing_unverified_running(self):
        code, calls = self.run_start(OLD, {NEW: False}, healthy=False)
        self.assertEqual(code, 1)
        self.assertEqual(calls[-1], (OLD, "down"))
        code, calls = self.run_start(OLD, {NEW: False}, broken_up=(OLD,))
        self.assertEqual(calls[-1], (OLD, "down"))


class Port(unittest.TestCase):
    def test_empty_or_missing_variable_uses_the_running_port_then_the_default(self):
        for value in ({}, {"SITE_PORT": ""}):
            with patch.dict(runtime.os.environ, value, clear=True):
                with patch.object(runtime, "current_port", lambda: 9099):
                    self.assertEqual(runtime.target_port(), 9099)
                with patch.object(runtime, "current_port", lambda: None):
                    self.assertEqual(runtime.target_port(), 8088)
        with patch.dict(runtime.os.environ, {"SITE_PORT": "8090"}):
            self.assertEqual(runtime.target_port(), 8090)


if __name__ == "__main__":
    unittest.main()
