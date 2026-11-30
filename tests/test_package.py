"""Check that the public package contains the files referenced by each client."""

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEAM_MANIFESTS = (
    "plugin/plugin.json",
    ".workbuddy-plugin/plugin.json",
    ".codebuddy-plugin/plugin.json",
)


def read_manifest(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class ReleasePackageTest(unittest.TestCase):
    def test_versions_and_marketplace_entry(self):
        codex = read_manifest(".codex-plugin/plugin.json")
        for path in TEAM_MANIFESTS:
            with self.subTest(manifest=path):
                team = read_manifest(path)
                self.assertEqual(team["name"], codex["name"])
                self.assertEqual(team["version"], codex["version"])

        for plugin in read_manifest(".agents/plugins/marketplace.json")["plugins"]:
            if plugin["name"] == codex["name"]:
                break
        else:
            self.fail("Codex plugin is missing from the marketplace")
        self.assertEqual((ROOT / plugin["source"]["path"]).resolve(), ROOT)
        self.assertTrue((ROOT / codex["mcpServers"]).is_file())
        for skill in ("red-chamber-codex", "dream-team-workflow"):
            self.assertTrue((ROOT / codex["skills"] / skill / "SKILL.md").is_file())

    def test_team_files_and_role_ids(self):
        for path in TEAM_MANIFESTS:
            with self.subTest(manifest=path):
                manifest = read_manifest(path)
                team = manifest["teamInfo"]
                lead = team["leadAgent"]
                self.assertEqual(lead, manifest["agentName"])
                self.assertEqual(len(team["memberAgents"]), 8)
                role_ids = {lead, *team["memberAgents"]}
                self.assertEqual(len(role_ids), 9)
                self.assertCountEqual(
                    [Path(path).stem for path in manifest["agents"]], role_ids
                )
                self.assertCountEqual(
                    [member["id"] for member in manifest["members"]], role_ids
                )
                for path in manifest["agents"]:
                    agent_file = ROOT / path
                    frontmatter = agent_file.read_text(encoding="utf-8").split("---", 2)[1]
                    self.assertIn(f"name: {agent_file.stem}", frontmatter.splitlines())
                for path in manifest["skills"]:
                    self.assertTrue((ROOT / path / "SKILL.md").is_file(), path)
                avatars = [manifest["avatar"], *(member["avatar"] for member in manifest["members"])]
                for path in avatars:
                    self.assertTrue((ROOT / path).is_file(), path)


if __name__ == "__main__":
    unittest.main()
