"""Tests for bashable task parsing and execution.

Run with:  python -m unittest discover -s tests -v
"""
import logging
import os
import tempfile
import unittest
from unittest import mock

from bashable.task import GlobalEnv, Task
from bashable.executor import Executor, TaskFailed

logging.disable(logging.CRITICAL)


def make_task(**overrides):
    task = {"NAME": "t", "DESCRIPTION": "d", "COMMANDS": ["true"]}
    task.update(overrides)
    return Task(task)


class TestGlobalEnv(unittest.TestCase):

    def test_user_at_top_level(self):
        self.assertEqual(GlobalEnv({"USER": "alice"}).user, "alice")

    def test_user_falls_back_to_variables(self):
        """sync_scripts/config.yaml nests USER under VARIABLES."""
        g = GlobalEnv({"VARIABLES": {"USER": "bob"}})
        self.assertEqual(g.user, "bob")

    def test_top_level_user_wins_over_variables(self):
        g = GlobalEnv({"USER": "alice", "VARIABLES": {"USER": "bob"}})
        self.assertEqual(g.user, "alice")

    def test_missing_user_raises(self):
        with self.assertRaises(ValueError):
            GlobalEnv({"WORKDIR": "/tmp"})


class TestTaskCommandForms(unittest.TestCase):

    def test_commands_list(self):
        self.assertEqual(make_task(COMMANDS=["a", "b"]).cmd, ["a", "b"])

    def test_singular_command_string(self):
        """The docstring promises COMMAND; config.yaml uses it."""
        t = Task({"NAME": "t", "DESCRIPTION": "d", "COMMAND": "rsync -avh a b"})
        self.assertEqual(t.cmd, ["rsync -avh a b"])

    def test_singular_command_list(self):
        t = Task({"NAME": "t", "DESCRIPTION": "d", "COMMAND": ["a", "b"]})
        self.assertEqual(t.cmd, ["a", "b"])

    def test_no_command_raises(self):
        with self.assertRaises(ValueError):
            Task({"NAME": "t", "DESCRIPTION": "d"})

    def test_name_and_description_required(self):
        with self.assertRaises(ValueError):
            Task({"DESCRIPTION": "d", "COMMAND": "true"})
        with self.assertRaises(ValueError):
            Task({"NAME": "t", "COMMAND": "true"})


class TestResolveGlobal(unittest.TestCase):

    def test_workdir_inherited_from_global(self):
        t = make_task()
        t.resolve_global(GlobalEnv({"USER": "u", "WORKDIR": "/tmp"}))
        self.assertEqual(t.workdir, "/tmp")

    def test_task_workdir_wins(self):
        t = make_task(WORKDIR="/var")
        t.resolve_global(GlobalEnv({"USER": "u", "WORKDIR": "/tmp"}))
        self.assertEqual(t.workdir, "/var")

    def test_variables_substitute_recursively(self):
        t = Task({"NAME": "t", "DESCRIPTION": "d", "COMMAND": "echo ${HOME_DIR}"})
        t.resolve_global(GlobalEnv({
            "USER": "anvayabn",
            "VARIABLES": {"USER": "anvayabn", "HOME_DIR": "/home/${USER}"},
        }))
        self.assertEqual(t.cmd, ["echo /home/anvayabn"])


class TestExecutorFailFast(unittest.TestCase):

    def test_failure_raises_and_stops(self):
        t = make_task(COMMANDS=["true", "false", "touch SHOULD_NOT_EXIST"])
        with tempfile.TemporaryDirectory() as d:
            t.workdir = d
            t.user = os.environ.get("USER", "")
            with self.assertRaises(TaskFailed):
                Executor(t).run()
            self.assertFalse(os.path.exists(os.path.join(d, "SHOULD_NOT_EXIST")))

    def test_ignore_errors_continues(self):
        t = make_task(COMMANDS=["false", "touch MARKER"], IGNORE_ERRORS=True)
        with tempfile.TemporaryDirectory() as d:
            t.workdir = d
            t.user = os.environ.get("USER", "")
            Executor(t).run()
            self.assertTrue(os.path.exists(os.path.join(d, "MARKER")))

    def test_empty_workdir_does_not_crash(self):
        """Popen(cwd='') used to raise FileNotFoundError."""
        t = make_task(COMMANDS=["true"])
        t.user = os.environ.get("USER", "")
        self.assertTrue(Executor(t).run())


class TestExecutorScript(unittest.TestCase):

    def test_script_runs_and_substitutes(self):
        with tempfile.TemporaryDirectory() as d:
            script = os.path.join(d, "s.sh")
            with open(script, "w") as f:
                f.write("#!/bin/bash\ntouch ${MARKER}\n")
            t = Task({"NAME": "t", "DESCRIPTION": "d", "SCRIPT": script,
                      "WORKDIR": d, "VARIABLES": {"MARKER": os.path.join(d, "OK")}})
            t.resolve_global(GlobalEnv({"USER": os.environ.get("USER", "")}))
            Executor(t).run()
            self.assertTrue(os.path.exists(os.path.join(d, "OK")))


class TestSudoPrefix(unittest.TestCase):

    def test_sudo_prefix_has_a_space(self):
        """f'sudo -u {user}' + cmd used to build 'sudo -u aliceecho hi'."""
        seen = {}

        class FakeProc:
            returncode = 0
            def communicate(self):
                return ("", "")

        def fake_popen(cmd, **kwargs):
            seen["cmd"] = cmd
            return FakeProc()

        with mock.patch("subprocess.Popen", side_effect=fake_popen):
            Executor.run_cmd("nobody-else", "/tmp", ["echo hi"], logging.getLogger("t"))

        self.assertIn("sudo -u nobody-else echo hi", seen["cmd"])


if __name__ == "__main__":
    unittest.main()
