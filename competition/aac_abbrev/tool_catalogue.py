"""Tools and request templates for the tool-call replay rows (make_replay.py tool-prompts).

None of these is a tool of general_check.py's tools suite (get_weather, convert_currency), which stays held out.
"""
from __future__ import annotations

import random

POOLS = {
    "city": ["Lisbon", "Pune", "Austin", "Nagoya", "Leeds", "Cusco", "Tampere", "Durban", "Izmir", "Calgary", "Hue",
             "Bergen", "Rabat", "Adelaide", "Krakow", "Medellin", "Busan", "Graz", "Mombasa", "Halifax"],
    "person": ["Priya", "Tomas", "Aiko", "Mariam", "Jonas", "Lucia", "Kwame", "Elif", "Noah", "Anjali"],
    "ticker": ["NVDA", "TSM", "SAP", "TM", "NESN", "SHOP", "INFY", "BHP", "ASML", "MELI"],
    "word": ["ephemeral", "tacit", "lucid", "arduous", "brisk", "candid", "obsolete", "frugal", "verbose", "placid"],
    "language": ["Spanish", "Tamil", "German", "Japanese", "Swahili", "Portuguese", "Hindi", "French", "Korean", "Arabic"],
    "phrase": ["good morning", "where is the station", "thank you very much", "I am running late", "see you tomorrow"],
    "dish": ["lentil soup", "pad thai", "shakshuka", "mushroom risotto", "fish tacos", "dal makhani", "ramen", "paella"],
    "film": ["a heist film", "a space documentary", "an animated comedy", "a courtroom drama", "a silent classic"],
    "song": ["some jazz", "a lo-fi playlist", "Beethoven's fifth symphony", "upbeat running music", "rain sounds"],
    "minutes": ["5", "12", "20", "45", "90"],
    "temp": ["18", "20", "21", "23", "25"],
    "date": ["March 3", "next Friday", "June 14", "tomorrow", "the 22nd"],
    "time": ["7 am", "9:30", "noon", "4 pm", "8:15 pm"],
    "order": ["A1042", "ZX-7781", "88213", "ORD-5567", "K-90211"],
    "topic": ["solar power", "the local elections", "football transfers", "the bond market", "space launches"],
    "amount": ["3", "12.5", "40", "250", "1.8"],
    "unit_pair": ["miles to kilometres", "pounds to kilograms", "cups to millilitres", "feet to metres", "ounces to grams"],
    "expr": ["17 * 43", "1250 / 8", "sqrt(2025)", "18% of 640", "2 ** 12"],
    "subject": ["Quarterly report", "Lunch on Thursday", "Invoice 2231", "Welcome aboard", "Travel plans"],
    "note": ["buy oat milk", "call the dentist", "renew the passport", "water the plants", "send the slides"],
    "repo": ["api-gateway", "mobile-app", "docs-site", "billing-service", "data-pipeline"],
    "file": ["report.pdf", "budget.xlsx", "notes.txt", "logo.png", "minutes.docx"],
}


def _tool(name: str, description: str, required: dict[str, str], templates: list[str]) -> dict:
    props = {k: {"type": "number" if t == "number" else "string"} for k, t in required.items()}
    return {"templates": templates, "tool": {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": props, "required": list(required)}}}}


S = "string"
CATALOGUE = [
    _tool("search_flights", "Find flights between two cities on a date.", {"origin": S, "destination": S, "date": S},
          ["Find me a flight from {city} to {city2} on {date}.", "Are there flights {city} to {city2} for {date}?",
           "I need to fly from {city} to {city2} {date}, what are my options?"]),
    _tool("get_stock_price", "Latest price of a stock by ticker symbol.", {"ticker": S},
          ["What is {ticker} trading at?", "Give me the current price of {ticker}.", "How is {ticker} doing today?"]),
    _tool("define_word", "Dictionary definition of an English word.", {"word": S},
          ["What does {word} mean?", "Define {word} for me.", "Look up the word {word}."]),
    _tool("translate_text", "Translate text into a target language.", {"text": S, "target_language": S},
          ["How do you say \"{phrase}\" in {language}?", "Translate \"{phrase}\" to {language}.",
           "Put \"{phrase}\" into {language} for me."]),
    _tool("find_recipe", "Search recipes by dish name.", {"dish": S},
          ["I want to cook {dish}, find a recipe.", "Got a recipe for {dish}?", "Show me how to make {dish}."]),
    _tool("search_movies", "Search films by description.", {"query": S},
          ["Recommend {film} to watch tonight.", "Find me {film}.", "Search for {film}."]),
    _tool("play_music", "Play music matching a request.", {"query": S},
          ["Play {song}.", "Put on {song}, please.", "Can you start {song}?"]),
    _tool("set_timer", "Start a countdown timer.", {"minutes": "number"},
          ["Set a timer for {minutes} minutes.", "Start a {minutes} minute timer.", "Remind me in {minutes} minutes."]),
    _tool("set_thermostat", "Set the home thermostat in degrees Celsius.", {"temperature": "number"},
          ["Set the heating to {temp} degrees.", "Make it {temp} in here.", "Change the thermostat to {temp}."]),
    _tool("create_calendar_event", "Add an event to the calendar.", {"title": S, "date": S, "time": S},
          ["Put {subject} on my calendar for {date} at {time}.", "Schedule {subject} on {date}, {time}.",
           "Add a calendar entry: {subject}, {date} at {time}."]),
    _tool("track_order", "Delivery status of an order by its number.", {"order_id": S},
          ["Where is my order {order}?", "Track order {order}.", "Has order {order} shipped yet?"]),
    _tool("get_news", "Recent news headlines about a topic.", {"topic": S},
          ["What's the latest on {topic}?", "Any news about {topic}?", "Give me headlines on {topic}."]),
    _tool("convert_units", "Convert a quantity between units of measure.", {"amount": "number", "conversion": S},
          ["Convert {amount} {unit_pair}.", "What is {amount} in {unit_pair}?", "Change {amount} from {unit_pair}."]),
    _tool("calculate", "Evaluate an arithmetic expression.", {"expression": S},
          ["What is {expr}?", "Calculate {expr}.", "Work out {expr} for me."]),
    _tool("send_email", "Send an email.", {"to": S, "subject": S, "body": S},
          ["Email {person} with the subject \"{subject}\" and say I'll be ten minutes late.",
           "Send {person} an email titled \"{subject}\" saying the files are attached.",
           "Write to {person}, subject \"{subject}\": the meeting moved to Monday."]),
    _tool("add_note", "Save a short note.", {"text": S},
          ["Note this down: {note}.", "Add a note to {note}.", "Save a reminder: {note}."]),
    _tool("get_local_time", "Current local time in a city.", {"city": S},
          ["What time is it in {city}?", "Tell me the local time in {city}.", "Is it morning in {city} right now?"]),
    _tool("find_hotels", "Search hotels in a city for a check-in date.", {"city": S, "check_in": S},
          ["Find a hotel in {city} for {date}.", "I need a room in {city} from {date}.", "Hotels in {city}, checking in {date}?"]),
    _tool("get_directions", "Directions between two places.", {"origin": S, "destination": S},
          ["How do I get from {city} to {city2}?", "Directions from {city} to {city2}, please.",
           "What's the route between {city} and {city2}?"]),
    _tool("book_table", "Reserve a restaurant table.", {"city": S, "date": S, "time": S, "people": "number"},
          ["Book a table for {amount_int} in {city} on {date} at {time}.", "Reserve dinner for {amount_int} in {city}, {date} {time}.",
           "Get me a table for {amount_int} people in {city} on {date} around {time}."]),
    _tool("list_open_issues", "List the open issues of a code repository.", {"repository": S},
          ["What issues are open on {repo}?", "Show the open issues for {repo}.", "List bugs still open in {repo}."]),
    _tool("read_file", "Read a file from the user's documents.", {"filename": S},
          ["Open {file} and tell me what's in it.", "Read {file}.", "What does {file} say?"]),
]


def requests(seed: int, per_template: int) -> list[dict]:
    """Requests that need one catalogue tool, each declared beside one to three other tools."""
    rng = random.Random(seed)
    rows = []
    for entry in CATALOGUE:
        for template in entry["templates"]:
            for _ in range(per_template):
                city, city2 = rng.sample(POOLS["city"], 2)
                fill = {k: rng.choice(v) for k, v in POOLS.items()}
                fill.update(city=city, city2=city2, amount_int=str(rng.randint(2, 8)))
                others = rng.sample([e["tool"] for e in CATALOGUE if e is not entry], rng.randint(1, 3))
                tools = [entry["tool"], *others]
                rng.shuffle(tools)
                rows.append({"source": "tool-catalogue", "prompt": template.format(**fill), "tools": tools,
                             "expects": entry["tool"]["function"]["name"]})
    return rows


def declared(seed: int, n: int) -> list[list[dict]]:
    """Tool lists to declare beside a request that needs none of them."""
    rng = random.Random(seed)
    return [rng.sample([e["tool"] for e in CATALOGUE], rng.randint(1, 3)) for _ in range(n)]
