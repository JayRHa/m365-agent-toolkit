"""Run one local MCP server. Only standard input/output, no network listener."""
import argparse
from typing import Annotated
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field
from worktools import SKILLS, lookup, gate, changes, variance, action_register

READ = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False)
work = MCPServer("Workday Tools")
rollout = MCPServer("Rollout Tools")


@work.tool(annotations=READ)
def find_skill(query: Annotated[str, Field(description="A role, workload or task such as Excel", max_length=300)]) -> dict:
    """Find up to five relevant local skill cards by keyword."""
    return {"matches": lookup(query)}


@work.tool(annotations=READ)
def sample_prompt(skill: Annotated[str, Field(description="Exact skill ID returned by find_skill", max_length=64)]) -> dict:
    """Get a fictional input and the expected outcome for a named skill."""
    if skill not in SKILLS:
        raise ToolError("Unknown ID. Use find_skill first.")
    return {k: SKILLS[skill][k] for k in ("prompt", "expected")}


@work.tool(annotations=READ)
def explain_variance(previous: Annotated[str, Field(description="Prior decimal amount as text")],
                     current: Annotated[str, Field(description="Current amount in the same unit")]) -> dict:
    """Calculate an exact decimal change. Omit a percentage for zero or negative baselines."""
    try:
        return variance(previous, current)
    except ValueError:
        raise ToolError("Use decimal amounts with a decimal point.") from None


@work.tool(annotations=READ)
def review_actions(lines: Annotated[list[str], Field(description="Rows of action, decision or question in type|summary|owner|date format", max_length=200)]) -> dict:
    """Count explicitly labeled decisions and flag incomplete tasks. Preserve source line numbers."""
    try:
        return action_register(lines)
    except ValueError:
        raise ToolError("Use up to 200 rows of type|summary|owner|date.") from None


@rollout.tool(annotations=READ)
def check_pilot(total: Annotated[int, Field(description="Entire eligible cohort", ge=1, le=100000000)],
                passed: Annotated[int, Field(description="Confirmed successes", ge=0)],
                failed: Annotated[int, Field(description="Confirmed failures", ge=0)],
                threshold: Annotated[int, Field(description="Required success percentage", ge=1, le=100)] = 95) -> dict:
    """Check a numerical rollout criterion across all eligible devices, including unknown results."""
    try:
        return gate(total, passed, failed, threshold)
    except ValueError:
        raise ToolError("Succeeded and failed counts must fit inside the eligible cohort.") from None


@rollout.tool(annotations=READ)
def compare_assignments(before: Annotated[list[str], Field(description="Earlier intent|target-id|filter-mode|filter-id rows. For example include|pilot|none|-")],
                        after: Annotated[list[str], Field(description="Proposed rows in the same format, using stable IDs")]) -> dict:
    """Compare direct include/exclude assignments with filters. Effective membership remains unknown."""
    try:
        return changes(before, after)
    except ValueError:
        raise ToolError("Provide at most 2,000 intent|target-id|filter-mode|filter-id rows per snapshot.") from None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", choices=["workday", "rollout"])
    selected = parser.parse_args().server
    (work if selected == "workday" else rollout).run(transport="stdio")
