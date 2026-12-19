"""Evergreen topic angles. When they run out, the AI invents new ones."""
import random

LONG = [
    "why you feel behind in life even when you're not",
    "why you're always tired even after sleeping",
    "why you can't stop scrolling at night",
    "what actually matters in your 20s",
    "what actually matters in your 30s",
    "how to stop wasting your evenings after work",
    "why you're smart but not successful",
    "why you procrastinate on things that matter to you",
    "how to become disciplined when you have no motivation",
    "why you feel lonely even around people",
    "how to stop overthinking everything",
    "why small habits change your whole life",
    "how to think long term in a short-term world",
    "life is short - how to spend it wisely",
    "why comparing yourself ruins your happiness",
    "how to rebuild your life when you feel stuck",
    "the quiet power of being boring and consistent",
    "why you feel drained after work",
    "how to be calm when everything feels urgent",
    "why your brain loves bad habits",
    "how to stop caring what people think",
    "why some people seem to have more time than you",
    "how to make friends as an adult",
    "why you lose motivation after a few days",
    "how to stop living on autopilot",
    "why rest is not laziness",
    "how to deal with Sunday-night anxiety",
    "the hidden cost of always being busy",
    "why your phone makes you feel empty",
    "how to start over at any age",
    "why you keep starting and never finishing",
    "how to handle failure without hating yourself",
    "why money doesn't fix stress (and what does)",
    "how to set goals you actually reach",
    "why you feel guilty when you relax",
    "how to have a good morning without a perfect routine",
    "what nobody tells you about getting older",
    "why you attract the wrong people",
    "how to be more confident in conversations",
    "why boredom is good for you",
    "how to protect your attention",
    "the difference between being busy and being productive",
    "why you feel unmotivated in your job",
    "how to stop people-pleasing",
    "why self-discipline is really self-respect",
    "how to recover from burnout slowly",
    "why your 'someday' list keeps growing",
    "how to make hard decisions with less fear",
    "why you should do things badly at first",
    "how to find what you actually want in life",
    "the 1% rule - getting slightly better every day",
    "why you can't focus anymore",
    "how to live with less regret",
    "why happiness is a side effect, not a goal",
    "how to deal with people who drain you",
    "why your environment matters more than willpower",
    "how to stop wasting your weekends",
    "why you feel like an imposter",
    "how to build a life you don't need a holiday from",
    "the art of saying no",
]

SHORT = [
    "you're not lazy, you're tired", "the 2-minute rule", "stop waiting for motivation",
    "why you can't sleep at night", "the comparison trap", "one habit that changes everything",
    "your phone is stealing your evenings", "rest is productive", "start before you're ready",
    "the power of a boring routine", "you are not behind", "protect your mornings",
    "small wins beat big plans", "the 5-second decision", "why you overthink at night",
    "do it badly first", "the friend you need to be to yourself", "say no more often",
    "your future self is watching", "the real reason you procrastinate", "walk when you're stuck",
    "one page a day", "energy, not time", "why discipline feels hard", "silence is a skill",
    "make it easy to start", "stop checking your phone first thing", "progress is quiet",
    "the 10-minute tidy", "be bored on purpose",
]


def pick(bank, used_titles_or_topics, n, seed=None):
    used = {u.lower() for u in used_titles_or_topics}
    free = [t for t in bank if t.lower() not in used]
    rnd = random.Random(seed)
    if len(free) < n:
        free = list(bank)
    rnd.shuffle(free)
    return free[:n]
