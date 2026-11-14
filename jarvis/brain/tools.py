"""
Optional ONLINE tools for Jarvis (live data).
All sources are free and need no API key:
  - Weather:   Open-Meteo
  - News:      Google News RSS
  - Knowledge: Wikipedia REST API

Each function returns a short, speakable string. Any network problem raises,
and router.py catches it and says "I couldn't reach the internet".
Install:  pip install requests
"""
import re
import xml.etree.ElementTree as ET

import requests

from jarvis.config import DEFAULT_CITY, TIMEOUT

HEADERS = {"User-Agent": "JarvisAssistant/1.0 (college project)"}

WMO = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 48: "fog", 51: "light drizzle", 53: "drizzle", 55: "heavy drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain", 71: "light snow", 73: "snow",
    75: "heavy snow", 80: "rain showers", 81: "rain showers",
    82: "violent rain showers", 95: "a thunderstorm", 96: "a thunderstorm with hail",
    99: "a thunderstorm with hail",
}


def _get(url, **params):
    r = requests.get(url, params=params, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    return r


# ---------------- Weather ----------------
def weather(city=None):
    city = city or DEFAULT_CITY
    geo = _get("https://geocoding-api.open-meteo.com/v1/search",
               name=city, count=1).json()
    if not geo.get("results"):
        return f"Sorry, I couldn't find a place called {city}."
    place = geo["results"][0]
    cur = _get(
        "https://api.open-meteo.com/v1/forecast",
        latitude=place["latitude"], longitude=place["longitude"],
        current="temperature_2m,apparent_temperature,relative_humidity_2m,"
                "weather_code,wind_speed_10m",
        timezone="auto",
    ).json()["current"]
    desc = WMO.get(cur["weather_code"], "unclear conditions")
    return (
        f"In {place['name']} it is {cur['temperature_2m']:.0f} degrees Celsius "
        f"with {desc}. It feels like {cur['apparent_temperature']:.0f}. "
        f"Humidity is {cur['relative_humidity_2m']:.0f} percent and wind speed "
        f"is {cur['wind_speed_10m']:.0f} kilometres per hour."
    )


# ---------------- News ----------------
def news(count=3):
    xml = _get("https://news.google.com/rss",
               hl="en-IN", gl="IN", ceid="IN:en").text
    items = ET.fromstring(xml).findall(".//item")[:count]
    titles = [i.find("title").text.rsplit(" - ", 1)[0] for i in items]
    return "Here are the top headlines. " + " ".join(
        f"Number {n}: {t}." for n, t in enumerate(titles, 1)
    )


# ---------------- Wikipedia ----------------
def wiki(topic):
    found = _get("https://en.wikipedia.org/w/rest.php/v1/search/page",
                 q=topic, limit=1).json().get("pages", [])
    if not found:
        return None
    summary = _get(
        "https://en.wikipedia.org/api/rest_v1/page/summary/" + found[0]["key"]
    ).json().get("extract", "")
    sentences = re.split(r"(?<=[.!?])\s+", summary)
    text = " ".join(sentences[:2]).strip()
    return text or None


# ---------------- Router ----------------
def try_tools(cmd):
    """cmd is lowercase text without punctuation. Returns a reply, or None."""
    if re.search(r"\b(weather|temperature|forecast)\b", cmd):
        m = re.search(r"\b(?:in|at|for)\s+([a-z ]+)$", cmd)
        return weather(m.group(1).strip() if m else None)

    if re.search(r"\b(news|headlines)\b", cmd):
        return news()

    m = re.match(r"^(?:tell me about|who is|who was)\s+(.+)$", cmd)
    if m:
        return wiki(m.group(1))

    return None
