import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from artifacts import FEATURES, SETS, bytecode, check_nested_classes, matches_server, forge_range, neo_range, report_row, sha256, verified, verify_gameplay
from profiles import groups, supported_groups


class ArtifactsTest(unittest.TestCase):
    def test_stale_inner_class_is_rejected(self):
        with patch("zipfile.ZipFile") as jar:
            jar.read.return_value = b"other/Adapter$Current"
            check_nested_classes(jar, ["other/Adapter.class", "other/Adapter$Current.class"])
            with self.assertRaises(ValueError):
                check_nested_classes(jar, ["other/Adapter.class", "other/Adapter$Old.class"])
            with self.assertRaises(ValueError):
                check_nested_classes(jar, ["other/Adapter$Current.class"])

    def test_exact_server_display_name(self):
        def log(display):
            return f"[main/INFO] Starting minecraft server version {display}\nStopping server"
        self.assertTrue(matches_server(log("26.4"), "26.4"))
        self.assertFalse(matches_server(log("26.4.1"), "26.4"))
        self.assertFalse(matches_server(log("26.3 Snapshot 1"), "26.3"))

    def test_forge_mixin_levels_are_distinct_from_runtime_jdks(self):
        catalog = {g.anchor: g for g in [*groups("forge"), *groups("forge", candidates=True)]}
        for anchor, jdk, target in [("1.20.6", 21, 17), ("1.21.11", 21, 21), ("26.4", 25, 21)]:
            with self.subTest(anchor=anchor):
                self.assertEqual(catalog[anchor].java, jdk)
                self.assertEqual(bytecode(catalog[anchor]), target)

    def test_two_games_on_one_forge_major(self):
        self.assertEqual(forge_range(["48.1.0", "49.0.2", "49.2.13"]), "[48.1.0,49),[49.0.2,50)")

    def test_adjacent_beta_pins(self):
        self.assertEqual(neo_range(["26.4.0.34-beta", "26.4.1.0-beta"]),
                         "[26.4.0.34-beta,26.4.1.0-beta),[26.4.1.0-beta,26.4.2)")

    def test_both_gameplay_phases_must_use_the_current_jars(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            hashes = {name: "abc" for name in FEATURES}
            (root / "sha256.json").write_text(json.dumps({f"inventory-{name}-1.jar": "abc" for name in hashes}))
            (root / "server.log").write_text("Starting minecraft server version 1.21.1\n" +
                                              "InvSuiteTest joined the game\nInvSuiteTest left the game\n" * 2 +
                                              "Stopping server")
            for phase in ("false", "true"):
                (root / f"client-{phase}.log").write_text(
                    f"INVSUITE_GAMEPLAY_PASS reconnect={phase} hotbar=1 logs=4 stone=5")
            verify_gameplay(root, hashes, "1")
            with self.assertRaises(ValueError):
                verify_gameplay(root, dict(hashes, sort="changed"), "1")
            (root / "client-true.log").write_text((root / "client-false.log").read_text())
            with self.assertRaises(ValueError):
                verify_gameplay(root, hashes, "1")

    def test_report_binds_bytes_installations_and_launch_logs(self):
        group = supported_groups()["1.21.11"]
        [(game, pin)] = group.runtimes.items()
        jars = {name: name.encode() for name in FEATURES}
        rows = [report_row(game, pin, case, sha256(jars)) for case in SETS]
        with tempfile.TemporaryDirectory() as directory, patch("artifacts.suite", return_value=jars):
            root = Path(directory)
            logs = root / "smoke-logs" / group.folder
            logs.mkdir(parents=True)
            report = logs / "report.json"
            report.write_text(json.dumps(rows))
            for row in rows:
                case = row["case"]
                text = f"Loading Minecraft {game} with Fabric Loader {pin}\n"
                if case == "server":
                    text += (f"Initializing Inventory Search server hooks\nStarting minecraft server version {game}\n"
                             "INVENTORYSEARCH_SERVER_SMOKE_TEST_PASS\nStopping server")
                else:
                    text += "Initializing Inventory Sort Core\n"
                    text += "".join(f"Initializing Inventory {name.title()} Mod\n" for name in SETS[case])
                    text += (f"INVENTORYSORT_SMOKE_TEST_PASS minecraftProfile={game} "
                             f"releaseProfile={group.label} installSet={case}")
                (logs / row["log"]).write_text(text)
            self.assertEqual(verified(group, root, "1"), jars)
            report.write_text(json.dumps(rows[:-1]))
            with self.assertRaises(ValueError):
                verified(group, root, "1")
            report.write_text(json.dumps(rows))
            with patch.dict(jars, {"sort": b"modified"}), self.assertRaises(ValueError):
                verified(group, root, "1")
            client = logs / rows[0]["log"]
            initial = client.read_text()
            for change in ("NoSuchMethodError", "Initializing Inventory Search Mod", "Mixin apply failed"):
                client.write_text(initial + "\n" + change)
                with self.assertRaises(ValueError):
                    verified(group, root, "1")
            client.write_text(initial.replace(pin, "0"))
            with self.assertRaises(ValueError):
                verified(group, root, "1")
