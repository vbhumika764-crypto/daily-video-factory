"""
Topic angles for Human Lessons TV.

Audience: young adults (18-30) - especially overthinkers and introverts - who want to grow.
Subjects that go viral in this niche: psychology, social skills, relationships, money, focus, stoic wisdom.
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
    # social skills & body language
    "the psychology of instantly likeable people",
    "small habits that make people respect you",
    "how to talk to anyone without feeling awkward",
    "body language signs people secretly like you",
    "why some people command a room without saying much",
    "how to stop being a pushover (without being rude)",
    "how to spot manipulation before it's too late",
    "signs someone is quietly jealous of you",
    "how to make a great first impression in 7 seconds",
    "why the quiet person in the room is often the smartest",
    # relationships & love
    "why we are attracted to people who hurt us",
    "the psychology of why people pull away",
    "signs you are in a one-sided friendship",
    "why you can't stop thinking about someone",
    "how to let go of someone you still care about",
    "the psychology of people who never say sorry",
    "why the right person feels calm, not chaotic",
    # money & success
    "the psychology of why you are always broke",
    "money habits that quietly keep you poor",
    "why rich people think differently about time",
    "the habits of people who become successful in their 20s",
    "why most people never start the thing they dream about",
    "the 5 skills that make you valuable anywhere",
    "why your salary doesn't make you feel rich",
    # productivity & focus
    "how to become dangerously focused",
    "the habits of people who seem to do everything",
    "how to stop wasting time without hating yourself",
    "the morning habits of calm, successful people",
    "how to study or work for hours without burning out",
    "the dopamine detox that actually works",
    "how to finish what you start for once",
    # stoic & life wisdom
    "stoic lessons that will change how you handle stress",
    "the art of not caring what people think - the stoic way",
    "life lessons most people learn too late",
    "things you should quit before 30",
    "rules for life nobody teaches you at school",
    "lessons from people at the end of their lives",
    "how to be unbothered: the quiet power of emotional control",
    "the harsh truths that will make you mentally stronger",
    # "signs you..." / "things you do because..." (the most-clicked title style in psychology)
    "signs you are an overthinker (and what it really means)",
    "signs you are smarter than you think",
    "signs you were the 'strong friend' growing up",
    "signs you are emotionally exhausted, not lazy",
    "things you do because you were the quiet kid",
    "things you do because you're secretly anxious",
    "things you do that make people trust you instantly",
    "signs you are outgrowing the people around you",
    "habits that show you have a deep mind",
    "signs you are a highly sensitive person",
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
    "a psychology trick to be more likeable", "how to win any argument calmly", "the 3-second rule for confidence",
    "signs someone secretly likes you", "how to spot a manipulator", "why silence makes people talk",
    "signs you're an overthinker", "things quiet people do", "signs you're emotionally exhausted",
    "things you do because you're anxious", "signs you're smarter than you think", "signs of a deep thinker",
    "the 50/30/20 money rule", "why you're always broke", "one money habit for your 20s",
    "how to focus for 2 hours", "the dopamine detox", "the 1% better rule",
    "a stoic trick for stress", "be unbothered", "things to quit before 30",
    "a life lesson people learn too late", "why the right person feels calm", "how to let go",
    "how to make people respect you", "eye contact psychology", "how to remember names",
    "the power of a pause in conversation", "why people pull away", "the friendship test",
]

# Quiz Shorts get comments ("comment your answer!"), which the algorithm loves. One every day.
QUIZ = [
    "QUIZ: what type of overthinker are you?", "QUIZ: are you an introvert or just tired?",
    "QUIZ: what drains your energy the most?", "QUIZ: which friend are you in your group?",
    "QUIZ: what is your hidden strength?", "QUIZ: how do you handle stress?",
    "QUIZ: what is your love language?", "QUIZ: are you a morning or night brain?",
    "QUIZ: what's your procrastination style?", "QUIZ: what would you do in this situation?",
    "QUIZ: how mentally strong are you?", "QUIZ: what is your comfort habit?",
    "QUIZ: which door would you choose?", "QUIZ: what does your first choice say about you?",
    "QUIZ: are you a people-pleaser?", "QUIZ: what kind of thinker are you?",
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
