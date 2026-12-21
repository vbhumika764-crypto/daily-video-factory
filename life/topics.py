"""
Topic angles for Human Lessons TV.

Audience: overthinkers and introverts, 18-30, who feel tired, behind or stuck.
Style: psychology hooks - "why your brain...", "what happens when...", "the hidden reason..." -
told as a story about Leo, then the lesson. Each line is an ANGLE; the AI writes the title.
When a bank runs out, the full list is reused (titles are still checked for repeats).
"""
import random

LONG = [
    # why your brain ...
    "why your brain replays embarrassing moments at 3 AM",
    "why your brain makes you overthink every message you send",
    "why your brain loves your phone more than your goals",
    "why your brain gives up on goals after 3 days",
    "why your brain tells you you're behind in life",
    "why your brain can't switch off at night",
    "why your brain remembers one insult more than ten compliments",
    "why your brain chooses the easy thing even when you know better",
    "why your brain feels tired after doing nothing all day",
    "why your brain hates starting but loves finishing",
    # the hidden reason ...
    "the hidden reason you feel drained around certain people",
    "the hidden reason you procrastinate on what matters most",
    "the hidden reason quiet people are underestimated",
    "the hidden reason you feel lonely even with friends",
    "the hidden reason you can't stop comparing yourself",
    "the hidden reason you always feel busy but get nothing done",
    "the hidden reason you need people's approval",
    "the hidden reason weekends never feel long enough",
    "the hidden reason you can't make decisions",
    "the hidden reason you feel guilty when you rest",
    # what happens when ...
    "what happens to your mind when you stop checking your phone for 7 days",
    "what happens when you stop explaining yourself to everyone",
    "what happens when an overthinker finally stops caring",
    "what happens when you spend one hour a day alone",
    "what happens when you stop chasing people",
    "what happens to your brain when you walk every day",
    "what happens when you go to bed at the same time for 30 days",
    "what happens when you start saying no",
    "what happens when you stop waiting to feel ready",
    "what happens when you do one hard thing every day",
    # introverts & overthinkers
    "the silent strengths of introverts nobody talks about",
    "why introverts get tired after social events (and how to recover)",
    "how overthinkers can finally make decisions",
    "why quiet people notice everything",
    "how introverts can be confident without changing who they are",
    "why overthinkers are often the kindest people in the room",
    "the overthinker's guide to falling asleep",
    "why introverts struggle at work (and how to stand out quietly)",
    "how to stop rehearsing conversations in your head",
    "why you feel like you're 'too much' or 'not enough'",
    # psychology of everyday life
    "the psychology of why we waste our 20s",
    "the psychology of why you can't finish what you start",
    "the psychology of people who seem calm all the time",
    "the psychology of why you keep attracting the wrong people",
    "the psychology of why Sunday nights feel heavy",
    "the psychology of why some people never feel happy",
    "the psychology of why small habits beat big goals",
    "the psychology of why you feel like an imposter",
    "the psychology of why breakups and endings hurt so much",
    "the psychology of why you pretend to be fine",
    # uncomfortable truths
    "the uncomfortable truth about motivation",
    "the uncomfortable truth about why you're not where you want to be",
    "the uncomfortable truth about being 'nice'",
    "the uncomfortable truth about your free time",
    "the uncomfortable truth about friendships after 25",
    "the uncomfortable truth about comfort",
    "nobody is coming to save you (and why that's good news)",
    "you are not lazy - here is what is actually going on",
    "the quiet signs you are growing even when it doesn't feel like it",
    "signs you are more mentally strong than you think",
]

SHORT = [
    "why your brain replays awkward moments", "the 3 AM thought loop", "you're not lazy, you're overstimulated",
    "why you check your phone without thinking", "the 2-minute rule for overthinkers", "why one insult sticks",
    "introverts aren't shy, they're selective", "why you rehearse conversations", "the real reason you can't sleep",
    "why rest makes you feel guilty", "the spotlight effect", "nobody is thinking about you that much",
    "why quiet people notice everything", "the 5-second rule for overthinkers", "your brain loves unfinished tasks",
    "why you feel behind at 25", "the comparison trap in one minute", "stop explaining yourself",
    "why social events drain introverts", "the friend who drains you", "why you say yes when you mean no",
    "the habit your brain secretly loves", "why starting is the hardest part", "the overthinker's off switch",
    "why you remember bad days more", "a signal you're healing", "why you procrastinate on easy tasks",
    "the 20-minute walk that resets your mind", "why your room affects your mood", "the quiet hour rule",
    "why you feel tired after scrolling", "what silence does to your brain", "the power of a slow morning",
    "why you replay old mistakes", "the one question that stops overthinking", "why calm people win",
    "stop waiting to feel ready", "your future self is watching", "why small wins feel so good",
    "the sign you need a break", "why you can't focus anymore", "the 'good enough' rule",
    "why texting feels so stressful", "how to leave a conversation without guilt", "the truth about motivation",
    "why you pretend to be fine", "one habit that quiets your mind", "the 10-minute brain dump",
]


def pick(bank, used_titles_or_topics, n, seed=None):
    used = {u.lower() for u in used_titles_or_topics}
    free = [t for t in bank if t.lower() not in used]
    rnd = random.Random(seed)
    if len(free) < n:
        free = list(bank)
    rnd.shuffle(free)
    return free[:n]
