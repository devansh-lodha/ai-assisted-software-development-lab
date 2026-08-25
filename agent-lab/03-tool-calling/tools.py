import datetime
import random
import urllib.parse
import urllib.request
import zoneinfo


def get_current_time(city: str) -> str:
    """Get current date and time for a given city using Python stdlib."""
    normalized = city.strip().replace(" ", "_").lower()
    tz_name = next(
        (tz for tz in zoneinfo.available_timezones() if normalized in tz.lower()),
        "UTC",
    )
    now = datetime.datetime.now(zoneinfo.ZoneInfo(tz_name))
    return now.strftime(f"%Y-%m-%d %H:%M:%S ({tz_name})")


def get_time_in(city: str) -> str:
    """Alias for get_current_time to support get_time_in(city)."""
    return get_current_time(city)


def get_current_weather(city: str) -> str:
    """Get current weather conditions for a city using wttr.in."""
    encoded_city = urllib.parse.quote(city.strip())
    url = f"https://wttr.in/{encoded_city}?format=%l:+%C+%t,+humidity+%h"
    req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
    with urllib.request.urlopen(req, timeout=5) as response:
        return response.read().decode("utf-8").strip()


def roll_dice(sides: int = 6) -> str:
    """Roll a virtual dice with a specified number of sides (default 6)."""
    if sides < 1:
        return "Error: Number of sides must be at least 1."
    result = random.randint(1, sides)
    return f"Rolled a {sides}-sided dice: result is {result}."


def calculator(expression: str) -> str:
    """Safely evaluate a mathematical expression."""
    allowed_chars = set("0123456789+-*/(). %^")
    if not all(c in allowed_chars for c in expression):
        return "Error: Expression contains disallowed characters."
    try:
        clean_expr = expression.replace("^", "**")
        val = eval(clean_expr, {"__builtins__": {}}, {})
        return f"{expression} = {val}"
    except Exception as e:
        return f"Error evaluating expression '{expression}': {e}"


AVAILABLE_TOOLS = {
    "get_current_time": get_current_time,
    "get_time_in": get_time_in,
    "get_current_weather": get_current_weather,
    "roll_dice": roll_dice,
    "calculator": calculator,
}

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time for a given city or timezone.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name (e.g. Tokyo, London, New York, Kolkata)",
                    }
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_time_in",
            "description": "Get current date and time for a specified city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name (e.g. Paris, Tokyo, London)",
                    }
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "Get current weather conditions for a given city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name (e.g. Paris, Tokyo, Gandhinagar)",
                    }
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "roll_dice",
            "description": "Roll a die with a specified number of sides (e.g., 6, 20, 100).",
            "parameters": {
                "type": "object",
                "properties": {
                    "sides": {
                        "type": "integer",
                        "description": "Number of sides on the die (default is 6)",
                    }
                },
                "required": ["sides"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Perform basic arithmetic calculations (e.g., '14 * 85 + 23').",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The math expression to evaluate",
                    }
                },
                "required": ["expression"],
            },
        },
    },
]
