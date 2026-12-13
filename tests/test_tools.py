import json
from pathlib import Path
import sys
import unittest
import zipfile
import yaml
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from bots import desk, pilot, run_turn
from worktools import SKILLS, GROUPS, changes, gate, variance, action_register

ROOT = Path(__file__).resolve().parents[1]


class Calculations(unittest.TestCase):
    def test_denominator(self):
        result = gate(50, 46, 2)
        self.assertEqual(result["unreported"], 2)
        self.assertFalse(result["threshold_met"])
        self.assertTrue(gate(50, 48, 0)["threshold_met"])
        self.assertFalse(gate(100000, 94999, 0)["threshold_met"])
        for args in [(21, 21, 1), (0, 0, 0), (12, -1, 1)]:
            with self.assertRaises(ValueError):
                gate(*args)

    def test_filters_and_duplicates(self):
        row = "include|pilot|none|-"
        other = "include|pilot|exclude|desk"
        result = changes([row, row], [other])
        self.assertEqual(result["added"], [other])
        self.assertEqual(result["removed"], [row])
        self.assertEqual(result["duplicate_rows"], 1)
        self.assertIsNone(result["effective_device_count"])
        with self.assertRaises(ValueError):
            changes(["pilot"], [])

    def test_decimal(self):
        self.assertEqual(variance("0.10", "0.30")["delta"], "0.20")
        self.assertIsNone(variance("0", "100")["percent"])
        self.assertEqual(variance("100", "87")["percent"], "-13.00")

    def test_no_invented_owner(self):
        items = action_register(["decision|Pilot||", "action|Review||Friday"])
        self.assertEqual(items["incomplete_actions"], [2])
        self.assertIsNone(items["rows"][1]["owner"])

    def test_packages(self):
        for group in GROUPS:
            ids = {x["id"] for x in group["skills"]}
            for kind in ("agent", "cowork", "cli"):
                with zipfile.ZipFile(ROOT / "packages" / (group["id"]+"-"+kind+".zip")) as package:
                    self.assertIsNone(package.testzip())
                    if kind == "cli":
                        self.assertEqual(json.loads(package.read("plugin.json"))["name"], "jr-"+group["id"])
                    else:
                        manifest = json.loads(package.read("manifest.json"))
                        for icon in manifest["icons"].values():
                            expected = 32 if icon.startswith("outline") else 192
                            data = package.read(icon)
                            self.assertEqual([int.from_bytes(data[i:i+4], "big") for i in (16,20)], [expected]*2)
                        if kind == "agent":
                            path = manifest["copilotAgents"]["declarativeAgents"][0]["file"]
                            spec = json.loads(package.read(path))
                            self.assertEqual(len(spec["conversation_starters"]), len(ids))
                            self.assertLessEqual(len(spec["instructions"]), 8000)
                            self.assertNotIn("actions", spec)
                            continue
                        self.assertEqual({Path(s["folder"]).name for s in manifest["agentSkills"]}, ids)
                    for slug in ids:
                        path = "skills/" + slug + "/SKILL.md"
                        body = package.read(path)
                        self.assertEqual((ROOT / path).read_bytes(), body)
                        meta = yaml.safe_load(body.decode().split("---", 2)[1])
                        self.assertEqual(meta["description"], SKILLS[slug]["description"])
                        self.assertEqual(meta["name"], slug)


class Clients(unittest.IsolatedAsyncioTestCase):
    async def test_sdk_turns(self):
        self.assertIn("excel-variance-notes", await run_turn(desk, "Excel"))
        self.assertIn("Check for", await run_turn(desk, "microsoft-365-agent"))
        self.assertIn("Below threshold", await run_turn(pilot, "50 46 2 95"))
        self.assertIn("Supply", await run_turn(pilot, "wrong"))

    async def test_stdio(self):
        requests = {
            "workday": [
                ("find_skill", {"query": "Outlook"}, "outlook-reply-desk"),
                ("sample_prompt", {"skill": "planner-handoff"}, "Alex"),
                ("review_actions", {"lines": ["action|Review||"]}, "incomplete_actions"),
                ("explain_variance", {"previous": "100", "current": "105"}, "5.00")],
            "rollout": [
                ("check_pilot", {"total": 50, "passed": 46, "failed": 2}, "92.0"),
                ("compare_assignments", {"before": [], "after": ["include|pilot|none|-"]}, "pilot")]}
        for name, calls in requests.items():
            settings = StdioServerParameters(command=sys.executable, args=[str(ROOT/"servers.py"), name])
            async with stdio_client(settings) as (read, write):
                async with ClientSession(read, write) as client:
                    await client.initialize()
                    tools = (await client.list_tools()).tools
                    self.assertEqual({t.name for t in tools}, {x[0] for x in calls})
                    for tool in tools:
                        self.assertTrue(tool.annotations.read_only_hint)
                    for tool, args, expected in calls:
                        result = await client.call_tool(tool, args)
                        self.assertFalse(result.is_error, result)
                        self.assertIn(expected, result.content[0].text)
                    if name == "rollout":
                        error = await client.call_tool("check_pilot", {"total": 5, "passed": 7, "failed": 0})
                        self.assertTrue(error.is_error)
                        self.assertIn("eligible cohort", error.content[0].text)
