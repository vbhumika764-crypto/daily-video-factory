"""
Topic angles for Human Lessons TV - "how humans really lived" explainers.

Format (the one that gets millions of views on channels like Ink Explainer):
an ~11-minute animated, faceless explainer that puts YOU inside an ancient human's situation and
answers an everyday question with high stakes - "What did ancient humans actually do all day?",
"How did they survive winter?", "When did humans start drinking alcohol?".
Subjects: ancient daily life, prehistoric survival, human evolution and migration, the origins of habits,
vices and inventions, and the science behind everyday things we take for granted.
Each line is an ANGLE; the AI writes the title. When a bank runs out, the full list is reused
(titles are still checked for repeats).
"""
import random

LONG = [
    # ancient daily life
    "what ancient humans actually did all day",
    "what ancient humans did when it rained for a whole week",
    "what ancient humans did at night before fire and after fire",
    "what a normal day looked like for a 10-year-old child 30,000 years ago",
    "what ancient humans ate in a normal week",
    "how ancient humans slept - and why they woke up in the middle of the night",
    "what ancient humans did when they got sick or hurt",
    "how ancient humans kept their teeth clean",
    "how ancient humans stayed clean without soap",
    "what ancient humans did for fun",
    "how ancient humans told time without clocks",
    "what ancient humans did with their dead",
    "how ancient humans raised their babies",
    "how old ancient humans really lived to be",
    "what ancient humans did when they were bored",
    "how ancient humans found water every day",
    "what an ancient human home really looked like",
    "how ancient humans made friends and chose partners",
    # survival
    "how ancient humans survived winter",
    "how ancient humans survived the ice age",
    "how ancient humans survived without doctors",
    "how ancient humans protected themselves from predators at night",
    "why ancient humans were the most terrifying animal alive",
    "how ancient humans hunted animals bigger than them",
    "what happened when an ancient human got lost",
    "how ancient humans survived a drought",
    "the deadliest animals ancient humans had to face",
    "how long you would survive alone in the stone age",
    "how long you would survive in every era of Earth",
    "how ancient humans dealt with hunger when food ran out",
    "how ancient humans survived extreme heat in the desert",
    # evolution & migration
    "why we are the only human species left",
    "what happened to the Neanderthals",
    "how ancient humans travelled the whole world on foot",
    "how ancient humans crossed oceans before boats were invented",
    "why humans lost their fur",
    "why humans started walking on two legs",
    "how humans got so smart so fast",
    "how the first humans reached America",
    "why humans have such big brains",
    "what the first language might have sounded like",
    "why some humans have different skin colours (the science, simply)",
    "what our ancestors looked like 1 million years ago",
    "how dogs became humans' best friends",
    # origins of habits, vices and inventions
    "when ancient humans started drinking alcohol",
    "the real reason humans started wearing clothes",
    "when humans first started cooking food",
    "how ancient humans discovered fire",
    "when humans started making music",
    "why humans started making art in caves",
    "how the first farmers changed everything (and why it made life harder)",
    "when humans started counting and using numbers",
    "how money was invented",
    "how writing was invented",
    "how the wheel was invented - and why it took so long",
    "when humans started brushing their hair and caring about looks",
    "the history of salt - why it was worth more than gold",
    "how ancient humans made the first medicines",
    "how bread was invented",
    "when humans started keeping pets",
    "how ancient people made the first shoes",
    "how ancient humans made the first boats",
    "how cheese was discovered by accident",
    "how the first cities began",
    "how ancient humans named the stars",
    # everyday things we take for granted
    "why we sleep 8 hours (and ancient humans didn't)",
    "why we crave sugar - the ancient reason",
    "why we fear the dark - an ancient instinct",
    "why we love sitting around a fire",
    "why we get goosebumps",
    "why we yawn - and why it is contagious",
    "why we have 7 days in a week",
    "why we eat 3 meals a day",
    "why we shake hands",
    "why we kiss",
    "why humans love gossip - the ancient reason",
    "why we feel scared of spiders and snakes",
    "why time feels faster as you get older",
    "why we cry",
    "why we laugh",
    "why we are afraid of being alone",
    "why we procrastinate - your stone-age brain explained",
    "why we overthink - an ancient survival trick",
    "why we care so much about what others think - the ancient reason",
    # what if / time travel
    "what would happen if you woke up 50,000 years ago",
    "could a modern human survive with a stone age tribe",
    "what a stone age human would think of your life today",
    "what life was like for a normal person in ancient Egypt",
    "what a normal day looked like in ancient Rome",
    "what a normal day looked like in a medieval village",
    "what a normal person ate in the middle ages",
    "how people survived before electricity",
    "how people kept food fresh before fridges",
    "how people stayed warm before heaters",
]

SHORT = [
    "why you get goosebumps",
    "why yawning is contagious",
    "why you jerk awake when falling asleep",
    "why you crave sugar",
    "why you fear the dark",
    "why you feel full of energy at night",
    "why humans lost their fur",
    "how ancient humans brushed their teeth",
    "what cavemen ate for breakfast",
    "how ancient humans made fire",
    "why fire changed the human brain",
    "how ancient humans told time",
    "why we have 7 days in a week",
    "why salt was worth more than gold",
    "how cheese was discovered by accident",
    "why we shake hands",
    "how dogs became our best friends",
    "what ancient humans did when it rained",
    "the first thing ancient humans did when they woke up",
    "why you love the sound of rain",
    "why we stare at fire",
    "the oldest song in the world",
    "the oldest joke ever written",
    "the oldest known shoe",
    "how ancient humans crossed rivers",
    "the animal ancient humans feared most",
    "why we get hiccups - an ancient reason",
    "why you blush",
    "why your stomach growls",
    "why you can't tickle yourself",
    "why we have fingerprints",
    "why your fingers wrinkle in water",
    "why we have eyebrows",
    "why we have wisdom teeth",
    "why music gives you chills",
    "why time flies when you're having fun",
    "how long a caveman would last in your city",
    "how ancient humans stayed warm at night",
    "how ancient humans found their way without maps",
    "how mammoths were hunted",
    "what Neanderthals were really like",
    "the strangest ancient medicine",
    "why ancient Romans used urine to wash clothes",
    "why ancient Egyptians shaved their heads",
    "how people cleaned themselves before soap",
    "why we celebrate birthdays",
    "how the first calendar was made",
    "why we clink glasses when we cheer",
    "why left-handed people exist",
    "why we sleep at night",
]

QUIZ = [
    "QUIZ: which ancient era would you survive the longest in",
    "QUIZ: which stone age job would you have",
    "QUIZ: which ancient invention could you not live without",
    "QUIZ: which ancient civilisation would you belong to",
    "QUIZ: which animal would you tame first in the stone age",
    "QUIZ: what would you do first if you woke up 50,000 years ago",
    "QUIZ: which survival skill would keep you alive",
    "QUIZ: which ancient food would you eat",
    "QUIZ: which ancient human species are you most like",
    "QUIZ: which era of history would you live in",
    "QUIZ: which item would you take back in time",
    "QUIZ: which ancient wonder would you visit",
]


def pick(bank, used_titles_or_topics, n, seed=None):
    used = {u.lower() for u in used_titles_or_topics}
    free = [t for t in bank if t.lower() not in used]
    rnd = random.Random(seed)
    if len(free) < n:
        free = list(bank)
    rnd.shuffle(free)
    out = free[:n]
    if bank is SHORT and n >= 3:                  # make the last Short of the day a quiz
        quiz = [q for q in QUIZ if q.lower() not in used] or list(QUIZ)
        out[-1] = rnd.choice(quiz)
    return out
