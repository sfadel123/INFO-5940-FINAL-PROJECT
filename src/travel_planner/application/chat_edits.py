"""Resolve a chat request against the current saved version before previewing it."""
from datetime import date, timedelta
import re
import unicodedata


def words(text):
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFKD", text.casefold()))


def resolve(message, plan, details):
    text = message.lower().strip()
    if re.search(r"\b(separate (?:lunch|dinner)|(?:lunch|dinner) (?:separately|anyway|after|at a restaurant))\b", text):
        return {"replan": True}
    if re.search(r"\b(?:don't|do not|never|cancel|instead of)\b", text):
        return {"message": "I’ve left the plan unchanged. What would you like to do?"}
    if re.search(r"\b(?:pace|slower|faster|relaxed|packed|travelers?|travellers?|lodging|hotel|vegetarian|vegan|interests?|add|include|avoid|remove|replace|trip dates|activities per day|overall budget)\b", text):
        return {"replan": True}
    move = re.search(r"\b(move|shift|reschedule|push|switch|change the date)\b", text)
    budget = re.search(r"\b(budget|spend|cap|limit|allowance|cost|price|expenses)\b|[$€£]", text)
    if budget and move:
        return {"message": "Let’s make one change at a time. Which should we tackle first?"}
    if budget or (not move and re.search(r"\bactivit(?:y|ies)\b", text) and re.search(r"\d", text)):
        currency = details.get("currency", "USD")
        units = {unit.upper() for unit in re.findall(r"\b(?:usd|eur|gbp|cad|aud|jpy|chf|inr)\b", text)}
        units.update(unit for symbol, unit in {"$": "USD", "€": "EUR", "£": "GBP",
                     "euros": "EUR", "dollars": "USD", "pounds": "GBP"}.items() if symbol in text)
        numbers = re.findall(r"\d+(?:[.,]\d+)*", text)
        if (not re.search(r"\bactivit(?:y|ies)\b", text) or len(numbers) != 1
                or units - {currency} or re.search(
                    r"[-−%]|\b(?:group|total|daily|day|overall|food|meals|lodging|more|less|by|increase by|decrease by|each night)\b|\d[km]\b", text)):
            return {"followup": "budget", "message": f"What activity budget should I use per person for the whole trip in {currency}? "
                    f"Try “Set the activity budget to {currency} 100 per person.”"}
        amount = numbers[0]
        if re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?", amount):
            amount = amount.replace(",", "")
        return {"kind": "budget", "amount": amount}
    if not move and not re.search(r"\b(?:to|on|for) (?:day \d|[a-z]+ \d|\d)", text):
        return {"replan": True}
    items = plan["activities"]
    subject = re.split(r"\s+(?:to|onto|until|for|on)\s+(?=(?:day\s+)?\d|[a-z]+ \d|(?:mon|tue|wed|thu|fri|sat|sun))", text)[0]
    keys = set(words(subject)) - set("a an the and of in on to at for please we can you my our move change from day".split())
    scores = []
    for item in items:
        title = item["title"].casefold()
        tokens = words(title + " " + (item.get("slot") or ""))
        scores.append(100 + len(title) if len(title) > 2 and title in subject else len(keys.intersection(tokens)))
    best = max(scores)
    indices = [i for i, score in enumerate(scores) if score == best]
    if not best or len(indices) != 1:
        return {"message": "Which stop should I move? Tell me its name and the new date."}
    index = indices[0]
    start, end = (date.fromisoformat(details[key]) for key in ("start", "end"))
    target = re.split(r"\b(?:to|onto|until|for|on|instead)\s+", text)[-1].strip(" ?.!")
    target = re.sub(r"(?<=\d)(st|nd|rd|th)\b|,|\bplease\b", "", target).strip()
    matches = []
    for offset in range((end - start).days + 1):
        day = start + timedelta(days=offset)
        labels = {day.isoformat(), f"day {offset+1}", day.strftime("%A").lower(), day.strftime("%a").lower(),
                  f"{day.month}/{day.day}", f"{day.month}/{day.day}/{day.year}"}
        for month in (day.strftime("%B").lower(), day.strftime("%b").lower()):
            for label in (f"{month} {day.day}", f"{day.day} {month}"):
                labels.update([label, f"{label} {day.year}"])
        if target in labels:
            matches.append(day)
    if len(matches) != 1:
        title = items[index]["title"]
        return {"followup": "date", "title": title,
                "message": f"Which day between {start} and {end} works for {title}?"}
    return {"kind": "move", "index": index, "day": matches[0]}
