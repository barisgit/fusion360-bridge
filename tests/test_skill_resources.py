import json
import unittest

from fusion360_bridge.server import mcp


class SkillResourceTests(unittest.IsolatedAsyncioTestCase):
    async def test_fusion360_cad_skill_is_discoverable_and_readable(self):
        resources = await mcp.list_resources()
        uris = {str(resource.uri) for resource in resources}

        expected = {
            "skill://index.json",
            "skill://fusion360-cad/SKILL.md",
            "skill://fusion360-cad/references/bridge-tools.md",
            "skill://fusion360-cad/references/modeling.md",
            "skill://fusion360-cad/references/validation-and-evidence.md",
        }
        self.assertTrue(expected.issubset(uris))

        index_contents = list(await mcp.read_resource("skill://index.json"))
        index = json.loads(index_contents[0].content)
        self.assertEqual(
            index,
            {
                "$schema": "https://schemas.agentskills.io/discovery/0.2.0/schema.json",
                "skills": [
                    {
                        "name": "fusion360-cad",
                        "type": "skill-md",
                        "description": (
                            "Use when controlling Fusion 360 through FusionBridge to "
                            "inspect, create, edit, or validate CAD; manage components, "
                            "bodies, parameters, materials, and sections; or capture "
                            "viewport evidence. Skip ordinary bridge source-code or "
                            "documentation changes that do not operate on a live Fusion "
                            "design."
                        ),
                        "url": "skill://fusion360-cad/SKILL.md",
                    }
                ],
            },
        )

        skill_contents = list(
            await mcp.read_resource("skill://fusion360-cad/SKILL.md")
        )
        self.assertIn("name: fusion360-cad", skill_contents[0].content)
        self.assertIn("# Fusion 360 CAD", skill_contents[0].content)

        bridge_contents = list(
            await mcp.read_resource(
                "skill://fusion360-cad/references/bridge-tools.md"
            )
        )
        self.assertIn("# FusionBridge tools", bridge_contents[0].content)


if __name__ == "__main__":
    unittest.main()
