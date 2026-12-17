"""Presentation only. Never use photo matches or descriptions to validate a stop."""
import json
from pathlib import Path
import re
from urllib.parse import quote

from .research import normalized, section

PHOTOS = json.loads((Path(__file__).parents[1] / "static/photos.json").read_text(encoding="utf-8"))


# Exact names are scoped to a city, including common names in translation.
PLACES = [
    ("Appian Way", "Appian Way|Via Appia|Appian Way & Catacombs of San Callisto",
     "Follow the route of one of Rome’s oldest roads. The catacombs of San Callisto lie along this ancient route."),
    ("Catacomb of Callixtus", "Catacombs of San Callisto|Catacombs of Callixtus",
     "An underground burial complex on the Appian Way, known for its Crypt of the Popes."),
    ("Bocca della Verità", "Bocca della Verità|Mouth of Truth|La Bocca della Verità",
     "Look for the open mouth carved into this ancient marble face in the portico of Santa Maria in Cosmedin."),
    ("Ara Pacis (archival view)", "Museum of the Ara Pacis|Ara Pacis Museum|Museo dell’Ara Pacis",
     "See the carved reliefs of the Ara Pacis, an ancient altar dedicated to peace under Emperor Augustus."),
    ("Campo de' Fiori", "Campo de’ Fiori|Campo de’ Fiori Market",
     "A public square south of Piazza Navona. Look for the market stalls if you visit during trading hours."),
    ("Galleria Nazionale d'Arte Moderna", "Galleria Nazionale d’Arte Moderna|Galleria Nazionale d’Arte Moderna e Contemporanea|National Gallery of Modern Art",
     "Explore Rome’s national collection of modern and contemporary art. Pick a room and compare how different artists approach the same subject."),
    ("Trevi Fountain", "Trevi Fountain|Fontana di Trevi",
     "An 18th-century fountain built into a palace façade. Look for the contrast between the carved figures and the rough stone below."),
    ("Bioparco di Roma", "Bioparco di Roma|Rome Zoo",
     "A zoological garden on the Villa Borghese estate, with outdoor paths between animal habitats."),
    ("Fontana delle Tartarughe", "Fontana delle Tartarughe|Turtle Fountain|Turtle Fountain (Fontana delle Tartarughe)",
     "A late Renaissance fountain in Piazza Mattei. Look up at the rim of the basin to spot the little turtles."),
    ("MAXXI", "MAXXI|MAXXI Museum|MAXXI National Museum of 21st Century Arts",
     "A museum of contemporary art and architecture in Flaminio. Notice how the curving galleries shape your route through the building."),
]
INDEX = {(city, normalized(alias)): (photo, summary)
         for photo, aliases, summary in PLACES for alias in aliases.split("|") for city in ("rome", "roma")}

TYPES = [
    ("Ice cream|gelato", "Gelato", "A chance to explore frozen desserts and compare flavors."),
    ("cookery|cooking|culinary|pasta class|pizza class", "Cooking school", "A hands-on culinary experience focused on preparing food. Check the provider’s menu and meeting point."),
    ("market|mercato|marché|mercado|bazaar", "Town square", "Browse the market stalls and see what local vendors are selling that day."),
    ("gallery|galleria|galerie|art museum|modern art", "Art museum", "Browse works of art at your own pace. Choose one piece to spend a little longer with."),
    ("museum|museo|musée|exhibition", "Museum", "Explore the exhibits and follow the story behind a few objects in the collection."),
    ("zoo|bioparco", "Zoo", "A chance to observe animals and learn about their habitats."),
    ("park|garden|gardens|jardin|parco|botanical", "Park", "Take a slower outdoor break along the paths and look for a quiet place to pause."),
    ("hike|hiking|trail|trek", "Hiking", "An outdoor walking route. Check the trail conditions and distance before setting out."),
    ("concert|jazz|live music", "Concert", "A music stop. Check the program and start time for your date."),
    ("ballet|opera|theatre|theater|dance", "Performing arts", "Explore the local performing arts scene. Check what is on during your visit."),
    ("cathedral|church|basilica|église|duomo|chapel", "Cathedral", "A place of worship where you can explore the architecture and decorative details. Respect services in progress."),
    ("square|plaza|piazza|walk|walking|neighborhood|quarter", "Town square", "Explore on foot and take in the street life and architecture around you."),
    ("castle|monument|palace|tower|ruins|historic|archaeological", "Architecture", "A chance to look at the building materials and architectural details that tell the story of this site."),
]
DINING = [
    ("pizza|pizzeria", "Pizza", "A pizza stop. Ask which toppings are in season."),
    ("sandwiches|sandwich|panini|paninis", "Sandwich", "A casual sandwich stop for a quick bite between visits."),
    ("gelato|ice cream", "Gelato", "A sweet break to sample a flavor or two."),
    ("bakery|forno|boulangerie|panificio", "Bakery", "A bakery stop. Look for bread or pastries fresh from the oven."),
    ("café|cafe|coffee|coffeehouse", "Coffeehouse", "A café break for a drink and a little time off your feet."),
    ("street food", "Street food", "A casual stop to try local street food."),
    ("trattoria|osteria", "Trattoria", "A traditional Italian eatery. Ask about the house specialty."),
    ("pasta|fettuccine|bucatini|spaghetti", "Pasta", "A chance to try a pasta dish and see how it is paired with a sauce."),
]


def describe(stop, destination, sources):
    title = stop["title"]
    name = normalized(title)
    food = stop.get("category") == "food"
    if stop.get("venue_detail") and stop.get("source_id") in sources:
        detail = stop["venue_detail"]
        if detail in section(title, sources[stop["source_id"]])[0]:
            fit = stop.get("fit_interest") or next(iter(stop.get("matched_requests",())),None)
            summary = detail
            if fit and normalized(fit) not in normalized(detail):
                summary = f"{detail.rstrip('.')}. A match for your interest in {fit}."
            return dict(description=summary, photo=PHOTOS["Restaurant" if food else "Town square"], example=True)
    place = INDEX.get((normalized(destination.split(",")[0]), normalized(re.split(" [–—] ", title)[0])))
    if place and not food and "_rank" not in stop:
        photo, summary = place
        article = "Museum of the Ara Pacis" if photo.startswith("Ara Pacis") else photo
        return dict(description=summary, photo=PHOTOS[photo], example=False,
                    reference="https://en.wikipedia.org/wiki/" + quote(article.replace(" ", "_")))
    source = sources.get(stop.get("source_id"))
    body = section(title, source)[0] if source and source.get("snippet") else ""
    if body:
        # Only surface a bounded excerpt from the matching record.
        _, binding = section(title, source)
        detail = stop.get("venue_detail")
        if not detail or detail not in body:
            detail = ""
            for line in body.splitlines():
                clean = re.sub(r"^[-*•#\s]+|^What:\s*", "", line).strip()
                if binding in ("heading", "title") or normalized(title) in normalized(clean):
                    sentence = re.split(r"(?<=[.!?])\s+", clean)[0]
                    if (32 <= len(sentence) <= 180 and len(sentence.split()) <= 25
                            and not re.search(r"(?i)(?:https?://|opening hours|ticket prices|[€£$]|\||\[\.\.\.\])", sentence)
                            and sentence.endswith((".", "!", "?"))):
                        detail = sentence
                        break
        if not detail and binding in ("heading", "listing"):
            # Limit guide claims to the named listing. Never turn a dish into a meal total.
            if food:
                line = next((line for line in body.splitlines() if normalized(title) in normalized(line)), "")
                detail = re.split(r"(?i), (?:most |with )?mains| (?:in the |at |around |for )?[£€]", line.lstrip("- *"))[0].strip(" ,.")
                if len(detail) <= len(title) + 12:
                    detail = ""
            elif re.search(r"(?i)free permanent collection", body):
                detail = f"{title} has a permanent collection. Check separate exhibition fees before visiting."
        if detail and len(detail.split()) <= 25 and not re.search(r"(?i)https?://|[€£$]|ignore previous", detail):
            return dict(description=detail, photo=PHOTOS["Restaurant" if food else "Town square"],
                        example=True, reference=source.get("url"))
    if stop.get("lesson") == "cooking" or re.search(r"\bcooking class\b", name):
        if "fettuccine" in name:
            return dict(description="A cooking class centered on fettuccine. Check the listing for the full menu and meeting point.",
                        photo=PHOTOS["Fettuccine"], example=True)
        return dict(description="A hands-on cooking lesson. Check the menu and meeting point with the instructor.",
                    photo=PHOTOS["Cooking school"], example=True)
    rules = DINING if food else TYPES
    photo, summary = ("Restaurant", "A " + stop.get("slot", "meal").lower() + " stop. Ask about the day’s specials and prices before ordering.") if food else (
        "Town square", "A stop to explore on your own. Open the travel source for details about what to see.")
    for text in [title, body[:220]]:
        match = next(((photo, summary) for pattern, photo, summary in rules
                      if re.search(r"\b(?:" + pattern + r")\b", text, re.I)), None)
        if match:
            photo, summary = match
            break
    if food:
        special = re.search(r"(?i)specialty at " + re.escape(title) + r":\s*([^\n.!?]{3,55})(?=[\n.!?]|$)", body)
        if special:
            summary = f"The travel guide highlights {special[1].strip()} as a house specialty."
    if source and not (food and special):
        category = stop.get("venue_type") or stop.get("characteristics", {}).get("subtype", "visit")
        summary = "The source identifies this stop but gives few details. Check the listing before visiting."
    return dict(description=summary, photo=PHOTOS[photo], example=True)
