
import os
import json

from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

from app.llm.prompts import SYSTEM_PROMPT
from app.tools.price_tools import get_item_price
from app.tools.inventory_tools import check_stock
from app.tools.order_tools import (
    place_order,
    get_order_by_id
)

from app.services.database import (
    save_session,
    save_message,
    get_chat_history
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from .env file")

client = Groq(api_key=api_key)


# Separate conversation history for every customer.
CONVERSATIONS = {}


def get_conversation(session_id):

    save_session(session_id)

    if session_id not in CONVERSATIONS:

        history = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        # Restore previous customer conversation from SQLite.
        saved_messages = get_chat_history(session_id)

        for message in saved_messages:
            history.append(message)

        CONVERSATIONS[session_id] = history

    return CONVERSATIONS[session_id]


tools = [
    {
        "type": "function",
        "function": {
            "name": "get_item_price",
            "description": "Get current food price.",
            "parameters": {
                "type": "object",
                "properties": {
                    "item_name": {"type": "string"}
                },
                "required": ["item_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_stock",
            "description": "Check current food stock.",
            "parameters": {
                "type": "object",
                "properties": {
                    "item_name": {"type": "string"}
                },
                "required": ["item_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_order_by_id",
            "description": "Find an existing order using its order ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"}
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "place_order",
            "description": "Prepare an order quote only. Never save an order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_name": {"type": "string"},
                    "customer_phone": {"type": "string"},
                    "item_name": {"type": "string"},
                    "quantity": {"type": "integer"}
                },
                "required": [
                    "customer_name",
                    "customer_phone",
                    "item_name",
                    "quantity"
                ]
            }
        }
    }
]


available_functions = {
    "get_item_price": get_item_price,
    "check_stock": check_stock,
    "get_order_by_id": get_order_by_id,
    "place_order": place_order
}


def record_external_exchange(
    user_message,
    assistant_result,
    session_id="default"
):

    history = get_conversation(session_id)

    assistant_content = json.dumps(
        assistant_result,
        ensure_ascii=False
    )

    history.append({
        "role": "user",
        "content": user_message
    })

    history.append({
        "role": "assistant",
        "content": assistant_content
    })

    # Save both messages permanently.
    save_message(session_id, "user", user_message)

    save_message(
        session_id,
        "assistant",
        assistant_content
    )


def record_system_note(note, session_id="default"):

    history = get_conversation(session_id)

    history[0]["content"] += "\n" + note


def ask_groq(message: str, session_id="default"):

    history = get_conversation(session_id)

    history.append({
        "role": "user",
        "content": message
    })

    # Save customer message in SQLite.
    save_message(session_id, "user", message)

    if len(history) > 21:
        history[:] = [history[0]] + history[-20:]

    for _ in range(5):

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=history,
            tools=tools,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        history.append(assistant_message)

        if not assistant_message.tool_calls:

            final_response = assistant_message.content or ""

            history[-1] = {
                "role": "assistant",
                "content": final_response
            }

            # Save final AI response in SQLite.
            save_message(
                session_id,
                "assistant",
                final_response
            )

            return final_response

        for tool_call in assistant_message.tool_calls:

            function_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            if function_name == "place_order":
                arguments["session_id"] = session_id

            function_to_call = available_functions.get(
                function_name
            )

            if function_to_call is None:
                result = {"error": "Unknown tool."}

            else:
                try:
                    result = function_to_call(**arguments)

                except Exception:
                    result = {
                        "error": "The requested operation could not be completed."
                    }

            history.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(
                    result,
                    ensure_ascii=False
                )
            })

    return "Sorry, I could not complete your request."
