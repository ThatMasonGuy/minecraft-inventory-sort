import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from artifacts import FEATURES, SETS, matches_server, neo_range, report_row, sha256, verified
from profiles import supported_groups


class ArtifactsTest(unittest.TestCase):
    def test_exact_server_display_name(self):
        def log(display):
            return f"[main/INFO] Starting minecraft server version {display}\nStopping server"
        self.assertTrue(matches_server(log("26.3 Snapshot 1"), "26.3-snapshot-1"))
        self.assertFalse(matches_server(log("26.3 Snapshot 10"), "26.3-snapshot-1"))
        self.assertFalse(matches_server(log("26.4.1"), "26.4"))
        self.assertFalse(matches_server(log("26.3 Snapshot 1"), "26.3"))

    def test_adjacent_beta_pins(self):
        self.assertEqual(neo_range(["26.4.0.34-beta", "26.4.1.0-beta"]),
                         "[26.4.0.34-beta,26.4.1.0-beta),[26.4.1.0-beta,26.4.2)")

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
