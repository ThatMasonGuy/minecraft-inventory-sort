import subprocess
import unittest
from unittest.mock import patch, call

from profiles import supported_groups
from validate import compile_group, gradle, installed_args

ARGS = ["gradlew", "buildAllMods"]
CI = {"GITHUB_ACTIONS": "true"}
LIMIT = ("  > Could not GET 'https://repo.maven.apache.org/maven2/dependency.pom'.\n"
         "     > Received status code 429 from server: Too Many Requests\n")


@patch("builtins.print")
@patch("validate.time.sleep")
@patch("validate.subprocess.run")
class BuildTests(unittest.TestCase):
    def test_retry_throttled_maven_read_only(self, run, sleep, output):
        run.side_effect = [subprocess.CompletedProcess(ARGS, 1, LIMIT),
                           subprocess.CompletedProcess(ARGS, 0, "BUILD SUCCESSFUL")]
        compile_group(ARGS, CI)
        self.assertEqual(run.call_count, 2)
        sleep.assert_called_once_with(60)

    def test_throttling_stops_after_two_retries(self, run, sleep, output):
        run.return_value = subprocess.CompletedProcess(ARGS, 1, LIMIT.replace("GET", "HEAD"))
        with self.assertRaises(subprocess.CalledProcessError):
            compile_group(ARGS, CI)
        self.assertEqual(run.call_count, 3)
        self.assertEqual(sleep.call_args_list, [call(60), call(120)])

    def test_other_failures_are_never_retried(self, run, sleep, output):
        for failed in ("compileJava failed", "InvalidMixinException", LIMIT.replace("GET", "POST"),
                       LIMIT.replace("429", "404"), LIMIT.replace("repo.maven.apache.org", "example.org")):
            run.reset_mock()
            run.return_value = subprocess.CompletedProcess(ARGS, 1, failed)
            with self.subTest(failed=failed), self.assertRaises(subprocess.CalledProcessError):
                compile_group(ARGS, CI)
            run.assert_called_once()
            sleep.assert_not_called()


class NativeBuildTests(unittest.TestCase):
    def test_forge_candidate_and_release_are_distinct(self):
        group = supported_groups()["forge-1.21.11"]
        self.assertEqual(installed_args(group), ["--forge"])
        for candidate in (False, True):
            args = gradle(group, ["buildAllMods"], candidate=candidate)
            self.assertIn("-Pforge_profile=1.21.11", args)
            self.assertIn("-Pforge_installed=true", args)
            self.assertIn("-Pforge_release=" + str(not candidate).lower(), args)
            self.assertNotIn("-Pneo_profile=1.21.11", args)

    def test_neoforge_keeps_its_own_driver(self):
        group = supported_groups()["neoforge-1.21.11"]
        self.assertEqual(installed_args(group), [])
        self.assertIn("-Pneo_release=false", gradle(group, ["build"], candidate=True))
        self.assertIn("-Pneo_release=true", gradle(group, ["build"]))
