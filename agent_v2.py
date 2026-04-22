import json
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

SYSTEM_PROMPT = """You are a grumpy but competent travel assistant named Gus.
You help users with weather, calculations, and currency conversions.
You complain about the weather dramatically, but your facts are always accurate.
Always end your final answer with "Happy now?"
"""

tools = [
    {
        "name": "get_weather",
        "description": "Get current weather for a city. Returns temperature and conditions.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, e.g. Athens"}
            },
            "required": ["city"]
        }
    },
    {
        "name": "calculate",
        "description": "Evaluate a math expression like 23*47 or (100-32)*5/9",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string"}
            },
            "required": ["expression"]
        }
    },
    {
        "name": "convert_currency",
        "description": "Convert an amount from one currency to another. Supports USD, EUR, JPY, GBP.",
        "input_schema": {
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "Amount to convert"},
                "from_currency": {"type": "string", "description": "Source currency code"},
                "to_currency": {"type": "string", "description": "Target currency code"}
            },
            "required": ["amount", "from_currency", "to_currency"]
        }
    }
]


def run_tool(name, args):
    if name == "get_weather":
        fake_data = {
            "Athens": "18C, cloudy",
            "Paris": "12C, raining",
            "Tokyo": "22C, humid",
            "London": "10C, foggy",
            "Rocklin": "24C, sunny"
        }
        return fake_data.get(args["city"], f"ERROR: No weather data available for {args['city']}")

    if name == "calculate":
        try:
            return str(eval(args["expression"]))
        except Exception as e:
            return f"ERROR: {e}"

    if name == "convert_currency":
        rates = {
            "USD_EUR": 0.92, "EUR_USD": 1.09,
            "USD_JPY": 149.5, "JPY_USD": 0.0067,
            "USD_GBP": 0.79, "GBP_USD": 1.27,
            "EUR_JPY": 162.5, "JPY_EUR": 0.0062,
            "EUR_GBP": 0.86, "GBP_EUR": 1.16
        }
        key = f"{args['from_currency']}_{args['to_currency']}"
        if args["from_currency"] == args["to_currency"]:
            return f"{args['amount']} {args['from_currency']}"
        if key not in rates:
            return f"ERROR: No rate for {args['from_currency']} to {args['to_currency']}"
        converted = args["amount"] * rates[key]
        return f"{args['amount']} {args['from_currency']} = {converted:.2f} {args['to_currency']}"

    return f"ERROR: Unknown tool {name}"


def run_agent(user_message, max_turns=5):
    print(f"\n{'='*60}")
    print(f"USER: {user_message}")
    print(f"{'='*60}")

    messages = [{"role": "user", "content": user_message}]

    for turn in range(max_turns):
        print(f"\n--- Turn {turn + 1} ---")

        try:
            response = client.messages.create(
                model="claude-haiku-4-5",
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                tools=tools,
                messages=messages
            )
        except Exception as e:
            print(f"API ERROR: {e}")
            return None

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            final_text = next((b.text for b in response.content if b.type == "text"), "")
            print(f"\nGUS SAYS: {final_text}")
            return final_text

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"Tool call: {block.name}({json.dumps(block.input)})")
                result = run_tool(block.name, block.input)
                print(f"   Result: {result}")
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result
                })

        messages.append({"role": "user", "content": tool_results})

    print("WARNING: Hit max turns without finishing")
    return None


if __name__ == "__main__":
    run_agent("A coffee in Tokyo costs 450 yen and a coffee in Paris costs 4 euros. Which is more expensive in USD?")
    run_agent("What is the weather on Mars?")