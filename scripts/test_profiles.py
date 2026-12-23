import unittest

from profiles import LOADERS, groups, select, supported_groups, version


class ProfilesTest(unittest.TestCase):
    def test_exact_fabric_runtime_files(self):
        for group in [*groups("fabric"), *groups("fabric", candidates=True)]:
            self.assertIn(group.anchor, group.runtimes)
            for game in group.runtimes:
                with self.subTest(game=game):
                    runtime = version(game)
                    self.assertEqual(runtime["minecraft_version"], game)
                    self.assertEqual(runtime["modrinth_game_versions"], game)
                    self.assertTrue(runtime["fabric_api_version"])
                    self.assertGreaterEqual(int(runtime["java_version"]), group.java)

    def test_no_overlapping_supported_games_or_unproven_ranges(self):
        catalog = supported_groups()
        self.assertEqual({g.loader for g in catalog.values()}, set(LOADERS))
        self.assertEqual(catalog["26.x"].label, "26.1-26.2")
        self.assertIn("26.3", catalog)
        self.assertNotIn("26.3-snapshot-1", catalog)
        for group in catalog.values():
            self.assertTrue(all(group.runtimes.values()))

    def test_select_explicit_groups_only(self):
        for bad in ("1.21.11,", "1.21.11,1.21.11", "../gradle", "smoke-26.1", "26.3-snapshot-1", "26.4-rc-1"):
            with self.assertRaises(ValueError):
                select(bad)
        for loader in LOADERS:
            for candidate in groups(loader, candidates=True):
                with self.assertRaises(ValueError):
                    select(candidate.key)
        self.assertEqual(len(select("1.21.11")), 1)
        self.assertEqual(len(select("26.x,neoforge-1.21.11,forge-1.21.11")), 3)

    def test_forge_exact_stable_releases(self):
        all_forge = [*groups("forge"), *groups("forge", candidates=True)]
        games = [game for group in all_forge for game in group.runtimes]
        expected = {g for group in groups("fabric") for g in group.runtimes} - {"1.20.5", "1.21.2"}
        self.assertCountEqual(games, expected)
        for group in all_forge:
            self.assertIn(group.anchor, group.runtimes)
            for game, pin in group.runtimes.items():
                self.assertEqual(group.java, int(version(game)["java_version"]))
                self.assertRegex(pin, r"^\d+\.\d+\.\d+$")
