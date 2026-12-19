"""
Topic bank + festival calendar so every episode has a fresh theme.
The least-recently-used topic is picked, so stories don't repeat.
Add your own topics or festival dates freely.
"""
import datetime as dt
import random

TOPICS = {
    "good habits": ["brushing teeth every morning and night", "washing hands before eating",
                    "sleeping on time", "eating vegetables", "drinking enough water", "tidying up toys",
                    "saying please and thank you", "taking a bath", "not wasting food",
                    "getting ready for school on time", "limiting screen time", "eating fruit instead of too many sweets"],
    "feelings": ["sharing with friends", "feeling jealous of a new friend", "being afraid of the dark",
                 "saying sorry", "being patient", "losing a game gracefully", "helping a sad friend",
                 "telling the truth", "being kind to someone who is different", "controlling anger",
                 "feeling nervous on the first day of school", "missing someone who went away",
                 "being brave to try something new", "not teasing others", "listening to others"],
    "safety": ["staying close to grown-ups in a crowded market", "never touching fire or a hot stove",
               "crossing the road only with a grown-up", "not opening the door to strangers",
               "wearing a helmet while cycling", "staying away from deep water without a grown-up",
               "what to do if you get lost", "not putting small things in your mouth"],
    "learning": ["counting from 1 to 10", "learning colours of the rainbow", "learning shapes",
                 "days of the week", "learning about opposites (big and small, hot and cold)",
                 "the alphabet adventure", "learning about the seasons", "how plants grow from seeds",
                 "where rain comes from", "why we have day and night", "learning about the five senses",
                 "the water cycle for little ones", "learning about animals and their homes",
                 "learning about planets and the moon", "telling time on a clock"],
    "nature & kindness": ["saving water", "planting a tree", "feeding birds in summer",
                          "keeping the park clean", "being gentle with animals", "not plucking flowers",
                          "helping an injured bird", "caring for a pet", "recycling and not littering",
                          "saving electricity"],
    "family & friends": ["helping Mummy in the kitchen", "respecting grandparents", "making a birthday surprise",
                         "welcoming a new baby in the family", "making a new friend", "teamwork in a race",
                         "a sleepover at Dadi's house", "a picnic with friends", "a rainy day indoors",
                         "a school sports day", "a lost puppy finds home", "a treasure hunt"],
    "adventure & fun": ["a magic paintbrush", "a talking cloud", "a trip to the mountains", "a day at the beach",
                        "the mystery of the missing mangoes", "building the best sandcastle", "a moon adventure dream",
                        "a kite festival", "a hide and seek surprise", "the giant pumpkin", "a train journey",
                        "a talent show", "a balloon that flew away", "a camping night under the stars",
                        "the brave little firefly", "a cooking competition", "the singing tree"],
}

RHYME_TOPICS = {
    "numbers": ["counting 1 to 5", "counting 1 to 10", "counting backwards from 5", "big numbers and small numbers"],
    "animals": ["farm animal sounds", "jungle animals", "birds in the sky", "little ducks at the pond",
                "the cow and the calf", "the busy little ants", "the happy little puppy", "fish in the water",
                "the monkey on the tree", "the elephant's walk"],
    "fruits & food": ["mangoes", "bananas", "colourful vegetables", "hot rotis", "healthy breakfast",
                      "the fruit basket", "laddoo party"],
    "actions": ["clap your hands", "jump and hop", "head shoulders knees and toes (our own version)",
                "dance with Golu", "the stretch and yawn rhyme", "march like a soldier"],
    "things around us": ["the train going chhuk chhuk", "the red bus", "the little boat", "the airplane",
                         "the bicycle bell", "the auto rickshaw"],
    "nature": ["rain rain on the roof", "the sun says good morning", "the moon and the stars",
               "the windy day", "the rainbow colours", "the little seed that grew", "the four seasons"],
    "habits": ["brush your teeth", "wash your hands", "bath time", "tidy up time", "bedtime lullaby",
               "say thank you", "eat your greens"],
    "learning": ["colours", "shapes", "days of the week", "months of the year", "the alphabet train",
                 "body parts", "opposites"],
    "family": ["my dadi", "papa's big hug", "mummy's kitchen", "my little brother", "my best friends"],
}

# Fixed-date occasions (month, day): idea.  Add lunar festivals each year
# in data/festivals.yaml if you want (format: "2027-03-22": "Holi").
FIXED = {
    (1, 1): "New Year - making a good resolution",
    (1, 26): "Republic Day - loving our country and flag",
    (4, 22): "Earth Day - taking care of our planet",
    (6, 5): "World Environment Day - planting trees",
    (8, 15): "Independence Day - freedom and flying the tricolour kite",
    (9, 5): "Teachers' Day - thanking our teachers",
    (10, 2): "Gandhi Jayanti - truth and cleanliness",
    (11, 14): "Children's Day - a special fun day for kids",
    (12, 25): "Christmas - giving gifts and kindness",
    (12, 31): "New Year's Eve - celebrating together",
}


def occasion_for(today, extra=None):
    """Return an occasion if one is today or within the next 3 days."""
    for d in range(0, 4):
        day = today + dt.timedelta(days=d)
        if extra and day.isoformat() in extra:
            return extra[day.isoformat()]
        if (day.month, day.day) in FIXED:
            return FIXED[(day.month, day.day)]
    return None


def pick_topics(n, history, today, seed=0, extra=None, bank=None, taken=()):
    used = {}
    for i, h in enumerate(history):
        used[h.get("topic")] = i          # later = more recent
    bank = bank or TOPICS
    all_t = [(cat, t) for cat, ts in bank.items() for t in ts if t not in taken]
    rnd = random.Random(today.toordinal() * 31 + seed)
    rnd.shuffle(all_t)
    all_t.sort(key=lambda ct: used.get(ct[1], -1))     # never-used first
    picks = []
    occ = occasion_for(today, extra) if bank is TOPICS else None
    if occ and occ not in taken:
        picks.append(("occasion", occ))
    cats = set()
    for cat, t in all_t:
        if len(picks) >= n:
            break
        if cat in cats and len(cats) < len(bank):
            continue                      # spread categories across the day
        cats.add(cat)
        picks.append((cat, t))
    return picks[:n]
