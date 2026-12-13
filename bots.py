"""Two Microsoft 365 Agents SDK handlers with a local, in-memory channel."""
import argparse
import asyncio
from microsoft_agents.activity import Activity, ResourceResponse
from microsoft_agents.hosting.core import AgentApplication, MemoryStorage, TurnContext, TurnState
from microsoft_agents.hosting.core.channel_adapter import ChannelAdapter
from worktools import SKILLS, gate, lookup



class OfflineConnections:
    """The terminal transport cannot request credentials or call external channels."""

    def unavailable(self, *args, **kwargs):
        raise RuntimeError("The offline channel does not support external connections")

    get_connection = get_default_connection = unavailable
    get_token_provider = get_token_provider_from_activity = unavailable
    get_default_connection_configuration = unavailable


desk = AgentApplication[TurnState](storage=MemoryStorage(), connection_manager=OfflineConnections())
pilot = AgentApplication[TurnState](storage=MemoryStorage(), connection_manager=OfflineConnections())


@desk.activity("message")
async def recommend(context: TurnContext, state: TurnState):
    text = (context.activity.text or "").strip()[:300]
    if text in SKILLS:
        sample = SKILLS[text]
        response = sample["prompt"] + "\n\nCheck for this outcome — " + sample["expected"]
    else:
        matches = lookup(text)
        response = "\n\n".join(f"{r['id']} — {r['use']}" for r in matches)
        response = response or "Try outlook, excel, pilot or sharepoint. Enter a skill ID for a worked case."
    await context.send_activity(response)


@pilot.activity("message")
async def assess(context: TurnContext, state: TurnState):
    try:
        fields = (context.activity.text or "").split()
        if len(fields) != 4 or not all(v.isascii() and v.isdigit() and len(v) <= 8 for v in fields):
            raise ValueError
        data = gate(*map(int, fields))
        status = "Threshold met" if data["threshold_met"] else "Below threshold"
        response = (f"{status} · {data['success_percent']}% of all eligible devices · "
                    f"{data['unreported']} unreported · {data['minimum_successes']} successes required. "
                    + data["note"])
    except ValueError:
        response = "Supply eligible, succeeded, failed and minimum percent as whole numbers. Try 50 46 2 95."
    await context.send_activity(response)


class Terminal(ChannelAdapter):
    def __init__(self):
        super().__init__()
        self.messages = []

    async def send_activities(self, context, activities):
        self.messages.extend(a.text for a in activities if a.type == "message")
        return [ResourceResponse(id=str(i)) for i, _ in enumerate(activities)]

    async def update_activity(self, context, activity):
        raise NotImplementedError

    async def delete_activity(self, context, reference):
        raise NotImplementedError


async def run_turn(bot, text):
    channel = Terminal()
    activity = Activity.model_validate({
        "type": "message", "id": "sample", "channelId": "emulator", "serviceUrl": "https://local.invalid",
        "from": {"id": "local-user"}, "recipient": {"id": "local-agent"},
        "conversation": {"id": "demo"}, "text": text,
    })
    await bot.on_turn(TurnContext(channel, activity))
    return "\n".join(channel.messages)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bot", choices=["desk", "pilot"])
    parser.add_argument("message", nargs="+")
    args = parser.parse_args()
    print(asyncio.run(run_turn(desk if args.bot == "desk" else pilot, " ".join(args.message))))
