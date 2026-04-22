import json
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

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
    }
]


def run_tool(name, args):
    if name == "get_weather":
        fake_data = {
            "Athens": "18C, cloudy",
            "Paris": "12C, raining",
            "Rocklin": "24C, sunny",
            "London": "10C, foggy"
        }
        return fake_data.get(args["city"], f"No weather data for {args['city']}")
    if name == "calculate":
        try:
            return str(eval(args["expression"]))
        except Exception as e:
            return f"Error: {e}"
    return "Unknown tool"


def run_agent(user_message, max_turns=5):
    messages = [{"role": "user", "content": user_message}]

    for turn in range(max_turns):
        print(f"\n--- Turn {turn + 1} ---")
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=1024,
            tools=tools,
            messages=messages
        )

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            final_text = next((b.text for b in response.content if b.type == "text"), "")
            print(f"\nFINAL ANSWER: {final_text}")
            return final_text

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"Calling tool: {block.name}({json.dumps(block.input)})")
                result = run_tool(block.name, block.input)
                print(f"   Result: {result}")
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result
                })

        messages.append({"role": "user", "content": tool_results})

    print("Hit max turns without finishing")


if __name__ == "__main__":
    run_agent("What is the weather in Athens and Paris? Then tell me the temperature difference in Fahrenheit.")

    