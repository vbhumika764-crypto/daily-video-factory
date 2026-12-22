# Human Lessons TV – daily video factory

Every day this repo writes, draws, voices and posts **4 long videos (12–15 min) + 4 Shorts/Reels** for
**Human Lessons TV** – on [Facebook](https://facebook.com/HumanLessonsTV) and [YouTube](https://youtube.com/@HumanLessonsTV).
Everything runs by itself on GitHub Actions. Nothing needs to be done by hand.

## What the videos are about

**How humans really lived – with a modern touch.** It's the same format as channels like *Ink Explainer*:
- *What did ancient humans actually do all day?* · *How did they survive winter?* · *When did humans start drinking alcohol?*
- Ancient daily life, prehistoric survival, evolution and migration, the origins of habits and inventions,
  and the science behind everyday things (*Why we get goosebumps*, *Why we fear the dark*).
- Every video puts **you** in the scene ("It's 40,000 years ago. You wake up on a cold cave floor…").
  It then links the past to **today**: there are "Then vs Now" scenes, cave-Leo next to modern Leo, and a
  *What this means for you today* chapter.
- The last Short of each day is a **quiz** ("Which ancient era would you survive?") to get comments.

## How it looks

- Hand-drawn stick figures on a white page, with handwritten captions and calm background music.
- **The cast:**
  - **Leo** (blue, always the same look): "you".
  - **Kai**: curly hair.
  - **Sam**: the classic black stickman.
  - **Sage**: the elder with glasses and a beard.
  - **Mia, Max, Rex, Ivy**: the rest of the cast. Their colours and hair change in every video.
- **Icons:** modern ones (phone, laptop, coffee) plus cave-era ones (cave, spear, fire, mammoth, wolf, torch,
  stone axe, hut, berries, tree, rain, snowflake, globe, DNA and more).
- **Voice:** a natural Microsoft Edge voice (Andrew). If that voice isn't available, the Kokoro voice is used instead.
- **Thumbnails:**
  - White background with big bold words, one of them in red.
  - Leo plus 1–2 friends reacting, with a speech bubble, an arrow or an icon.
  - Each video gets a different thumbnail.

## Daily timetable (India time)

| | Facebook | YouTube (US evening = next morning in India) |
|---|---|---|
| Shorts | 17:30 · 19:00 · 20:30 · 22:00 | 05:00 · 06:00 · 07:00 · 08:00 |
| Long videos | 18:15 · 19:45 · 21:15 · 22:45 | 05:30 · 06:30 · 07:30 · 08:30 |

- The run starts at **13:00 IST** and makes everything, then each post waits for its time.
- Each run is named **HL-<number>** in the Actions tab.
- The videos stay in the run's **Artifacts** for 3 days.
- A Claude scheduled task checks both sites every night at about 22:52 IST and sends an email if anything failed.

## Buttons (GitHub → Actions → choose one → *Run workflow*)

| Workflow | What it does |
|---|---|
| **Daily life-lesson videos** | The daily run. You can also run it by hand: `only` = how many items (`-1` = one Short), `no_upload` = make but don't post, `post_now`, `youtube`, `skip_facebook` |
| **Post an earlier run's videos to Facebook** | Posts the videos from an earlier run (give its run ID) to Facebook right away |
| **Post an earlier run's videos to YouTube** | Same, for YouTube. It schedules or publishes depending on the time |
| **Check both socials** | Lists what is really posted or scheduled on Facebook and YouTube and compares it with the used-topics list. Set `update` = `true` to remove topics that are on neither site, so they can be made again |

## Where things are

| File | What it controls |
|---|---|
| `config.yaml` | How many videos, posting times, voice, music volume, YouTube settings |
| `life/topics.py` | The list of topics for long videos, Shorts and quizzes |
| `life/script.py` | How the AI writes each script (story style, modern touch, titles, descriptions) |
| `life/cast.py` | The stick-figure characters |
| `life/icons_ancient.py` | The cave-era icons |
| `life/thumbs.py` | Thumbnails |
| `main.py` | The daily run, hashtags and the description footer |
| `data/life_history.json` | Topics already used, so they are not repeated |

## Keys (GitHub → Settings → Secrets → Actions)

`GEMINI_API_KEY` (script writer) · `GROQ_API_KEY` (backup writer) · `FB_PAGE_ID` · `FB_PAGE_TOKEN` ·
`YT_CLIENT_ID` · `YT_CLIENT_SECRET` · `YT_REFRESH_TOKEN`

- Never paste keys into chats or files. Add them only as GitHub secrets.
- The Facebook key lasts about 60 days, so renew it around **mid-February**. See [SETUP.md](SETUP.md).

**First-time setup: [SETUP.md](SETUP.md)**
