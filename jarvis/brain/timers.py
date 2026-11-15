"""Timers and reminders, kept in memory (they are lost when Jarvis stops)."""
import datetime
import re

ONES = ("one two three four five six seven eight nine ten eleven twelve thirteen "
        "fourteen fifteen sixteen seventeen eighteen nineteen").split()
TENS = "twenty thirty forty fifty sixty".split()
NUMBER_WORDS = re.compile(
    rf"\b(?:({'|'.join(TENS)})(?: ({'|'.join(ONES[:9])}))?|({'|'.join(ONES)}))\b")
UNIT_SECONDS = {"h": 3600, "m": 60, "s": 1}
CANCEL = re.compile(r"^(cancel|stop|delete|clear|remove)( all| the| my| every)* (timers?|reminders?)( please)?$")
LIST = re.compile(r"^(list|show|check)( me)?( all| the| my)* (timers?|reminders?)( please)?$"
                  r"|^(what|which) (timers|reminders)( do i have| are set| are running)?$"
                  r"|^(do i have )?any (timers|reminders)$")
HINT = "Tell me when, for example: remind me to call mom in 10 minutes."
BAD_TIME = "Sorry, I didn't understand the time. Try: remind me at 5 PM to call mom."

items = []      # {"due": datetime, "task": reminder text or None for a timer, "say": sentence when due}


def now():
    return datetime.datetime.now()


def words_to_digits(text):
    """"five" -> "5", "twenty five" -> "25"."""
    def number(m):
        if m.group(3):
            return str(ONES.index(m.group(3)) + 1)
        return str(20 + 10 * TENS.index(m.group(1)) + (ONES.index(m.group(2)) + 1 if m.group(2) else 0))
    return NUMBER_WORDS.sub(number, text)


def spell(seconds, adjective=False):
    """"1 hour 30 minutes"; with adjective=True the units stay singular ("5 minute timer")."""
    parts = []
    for name, size in (("hour", 3600), ("minute", 60), ("second", 1)):
        n, seconds = divmod(seconds, size)
        if n:
            parts.append(f"{n} {name}{'s' * (n != 1 and not adjective)}")
    return " ".join(parts) or "0 seconds"


def parse_duration(text):
    """Seconds in phrases like "5 minutes", "1 hour 30 minutes", "half an hour". 0 if none."""
    total = 0.0
    for n, unit in re.findall(r"\b(\d+(?:\.\d+)?|half an?|an?)\s*(hour|hr|minute|min|second|sec)s?\b",
                              words_to_digits(text)):
        value = 0.5 if n.startswith("half") else 1 if n in ("a", "an") else float(n)
        total += value * UNIT_SECONDS[unit[0]]
    return round(total)


def parse_clock(text):
    """Next datetime for a clock time like "5 30 pm" (the spoken "5:30 p.m."). None if not understood."""
    text = re.sub(r"\b([ap]) m\b", r"\1m", words_to_digits(text))
    m = re.search(r"\b(\d{1,2})(?: (\d{2}))? ?(am|pm)\b", text)
    if not m or not 1 <= int(m.group(1)) <= 12 or int(m.group(2) or 0) > 59:
        return None
    hour = int(m.group(1)) % 12 + (12 if m.group(3) == "pm" else 0)
    target = now().replace(hour=hour, minute=int(m.group(2) or 0), second=0, microsecond=0)
    return target if target > now() else target + datetime.timedelta(days=1)


def remind(cmd):
    m = re.search(r"remind me (in|at) (.+?) to (.+)$", cmd)
    kind, when, task = m.groups() if m else (None, None, None)
    if not m:
        m = re.search(r"remind me to (.+) (in|at) (.+)$", cmd)
        if not m:
            return HINT if "remind me to" in cmd else None
        task, kind, when = m.groups()
    if kind == "in":
        seconds = parse_duration(when)
        due = now() + datetime.timedelta(seconds=seconds) if seconds else None
    else:
        due = parse_clock(when)
    if not due:
        return BAD_TIME
    items.append({"due": due, "task": task, "say": f"Reminder: {task}."})
    if kind == "in":
        return f"Okay, I will remind you in {spell(seconds)} to {task}."
    day = " tomorrow" if due.date() > now().date() else ""
    return f"Okay, I will remind you at {due.strftime('%I:%M %p').lstrip('0')}{day} to {task}."


def describe():
    if not items:
        return "You have no timers or reminders."
    parts = []
    for i in sorted(items, key=lambda i: i["due"]):
        left = spell(max(0, int((i["due"] - now()).total_seconds())))
        parts.append(f"a timer with {left} left" if i["task"] is None
                     else f"a reminder to {i['task']} in {left}")
    return "You have " + "; ".join(parts) + "."


def handle(cmd):
    """Set, list or cancel timers and reminders. Returns the sentence to say, or None if cmd is not one."""
    if "remind me" in cmd:
        return remind(cmd)
    if CANCEL.match(cmd):
        count = len(items)
        items.clear()
        return f"Cancelled {count} item{'s' * (count != 1)}." if count else "You have no timers or reminders."
    if LIST.match(cmd):
        return describe()
    if re.search(r"\btimer\b", cmd):
        seconds = parse_duration(cmd)
        if seconds:
            items.append({"due": now() + datetime.timedelta(seconds=seconds), "task": None,
                          "say": f"Time's up! Your {spell(seconds, True)} timer is done."})
            return f"Timer set for {spell(seconds)}."
    return None


def pop_due():
    """Remove and return the sentences of every timer or reminder that is due."""
    t = now()
    done = sorted((i for i in items if i["due"] <= t), key=lambda i: i["due"])
    items[:] = [i for i in items if i["due"] > t]
    return [i["say"] for i in done]