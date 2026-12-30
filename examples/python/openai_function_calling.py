"""
OpenAI function-calling example — exposes 4jawaly tools to GPT.
Requires: pip install openai
"""
import json
import argparse
from openai import OpenAI
import jawaly_client as j

client = OpenAI()

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "sms_send",
            "description": "Send SMS via 4jawaly",
            "parameters": {
                "type": "object",
                "required": ["text", "numbers", "sender"],
                "properties": {
                    "text": {"type": "string"},
                    "numbers": {"type": "array", "items": {"type": "string"}},
                    "sender": {"type": "string"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "wa_text",
            "description": "Send WhatsApp text",
            "parameters": {
                "type": "object",
                "required": ["phone", "body"],
                "properties": {
                    "phone": {"type": "string"},
                    "body": {"type": "string"},
                },
            },
        },
    },
]

DISPATCH = {"sms_send": j.sms_send, "wa_text": j.wa_text}


def run(user_message, *, confirm=None):
    messages = [{"role": "user", "content": user_message}]
    while True:
        resp = client.chat.completions.create(
            model="gpt-4o", messages=messages, tools=TOOLS
        )
        msg = resp.choices[0].message
        messages.append(msg)
        if not msg.tool_calls:
            return msg.content
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments)
            if confirm is None or not confirm(call.function.name, args):
                return "Cancelled before sending."
            result = DISPATCH[call.function.name](**args)
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result),
            })


def confirm_send(name, args):
    print(name, json.dumps(args, ensure_ascii=False))
    return input("Send this message? Type SEND to confirm: ").strip() == "SEND"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a 4Jawaly tool-use example")
    parser.add_argument("prompt")
    print(run(parser.parse_args().prompt, confirm=confirm_send))
