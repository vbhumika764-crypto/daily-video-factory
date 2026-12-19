# Golu & Friends — Daily Cartoon Factory

Every day this system automatically:

1. picks a fresh topic (good habits, feelings, safety, learning, adventure, festivals) and never repeats one
2. writes a new story with the free Google Gemini AI, using the same 4 characters every time
3. gives each character its own free voice (Hindi or English)
4. animates the episode with lip-sync, camera moves, music, sound effects, colour subtitles, a quiz and a subscribe end card
5. makes sure every video is **at least 5 minutes** long
6. creates a click-worthy thumbnail
7. posts to your **Facebook Page** and **YouTube channel** at the times you choose

**Cost: ₹0.** It runs on GitHub's free servers. Everything here is free: Gemini's free tier, Microsoft Edge voices, the Facebook and YouTube APIs, and GitHub Actions.

**The village of Khushipur** (hand-drawn black & white line-art style):
- **Golu's family:** 👦 Golu (boy with a cap), 👧 Mishti (clever cousin), 👶 Toto (funny little brother), 👵 Dadi (grandma), 👨 Papa, 👩 Mummy, 🐶 Moti the dog
- **Friends:** Chintu (smart but easily scared), Pinky (fast and fearless), Bablu (always hungry)
- **Villagers:** Masterji (teacher), Lala Uncle (shopkeeper), Kisan Chacha (farmer), Doctor Didi
- **Places:** homes, school, banyan-tree square with the well, Lala Store, clinic, farm, pond, plus park, market, forest, river and more

The story AI picks the villagers who fit each day's topic (Doctor Didi for health, Masterji for learning, and so on). Each character has their own voice, personality and catchphrase.

**Storytelling tricks built into every episode:** an opening mystery, three tries before the hero succeeds, a running joke, "Can you guess?" pauses where kids answer the screen, sound words with matching sound effects, cartoon emotion symbols (! ? tears, sweat drops, sparkles), dramatic zoom-ins, scene captions ("That evening..."), a surprise twist, and slower, clearer voices.

**Every day it makes 16 brand-new posts** (change it under `daily_plan` in `config.yaml`):

| | Hindi | English |
|---|---|---|
| Long videos (5+ min) | funny story, rhyme compilation (3 new sung rhymes), kid-friendly spooky story, motivational story | same |
| Shorts / Reels | funny mini story, new sung rhyme, spooky mini story, motivational mini story | same |

Genres: **funny** (slapstick, silly plans), **spooky** (gentle "ghost" mysteries that always turn out harmless; night scenes in a chalk-on-blackboard look), **motivational** (try, fail, practise, succeed). You can also use plain `story` (lesson stories) or `song` (lesson song with sing-along).

**Real singing:** rhymes and songs are sung, not spoken. Each syllable lands on the beat and on a note of a catchy tune, the chorus keeps the same melody every time, and the music chords follow the tune.

**Stick-figure techniques:** borrowed from the top stick-figure channels (Alan Becker, Pencilmation): a pencil draws props onto the screen, motion lines show action, and the stories include visual gags that work with the sound off.

**Posting:** 4 rounds, 2 hours apart: **12:00, 2:00, 4:00 and 6:00 pm** India time (`posting_rounds_ist`). Each round posts 1 Hindi video, 1 Hindi Short, 1 English video and 1 English Short to YouTube and your Facebook Page.

**No duplicates:** every item gets its own topic. Every new title and rhyme is checked against everything already made (saved in `data/history.json`). Anything too similar is rewritten before it's animated. Shorts are standalone stories and rhymes, never clips from the long videos.

**Tip:** make the GitHub repository **Public**. Your keys stay hidden in Secrets either way, but public repositories get unlimited free GitHub Actions minutes and storage. A private one may run out with 16 videos a day.

---

## Before you start: 2 rules that decide whether you earn money

1. **YouTube "inauthentic content".** YouTube won't pay channels that post mass-produced, template-looking AI videos. To protect your channel:
   - Start with **2–3 episodes a day** on YouTube. Raise it only when views are growing.
   - Watch a few episodes every week. Fix anything that looks wrong.
   - Add your own touch: your intro voice, your own songs, real comments to viewers.
   - Use `daily_episodes` in `config.yaml` to change how many you make.
2. **Made for kids.** Kids' cartoons must be marked "Made for kids" on YouTube. This is the law (COPPA), and the system does it automatically. On these videos, comments are off and ads earn less, so plan for that.

No system can guarantee a video goes viral. This one uses what works for kids' channels: a hook in the first 5 seconds, characters kids recognise, catchphrases, chants they can repeat, a quiz that makes them rewatch, subtitles for silent Facebook autoplay, and an end card. After that, results depend on consistency and on what your audience likes.

---

## Setup (about 1 hour, one time only)

You need a computer for setup only. After that, everything runs by itself.

### Step 1 — Put the code on GitHub (free)

1. Create a free account at **github.com**.
2. Click **New repository**, name it `kids-cartoon-factory`, choose **Public** (keys stay secret in GitHub Secrets; public gets unlimited free minutes), and click **Create**.
3. Click **uploading an existing file** and drag in **all** the files from this folder, including the hidden `.github` folder. Then click **Commit**.
   - Tip: if the `.github` folder doesn't upload, create the file by hand: **Add file → Create new file**, type the name `.github/workflows/daily.yml`, and paste in the contents of that file.

### Step 2 — Free story AI key (Gemini)

1. Go to **aistudio.google.com** and sign in with Google.
2. Click **Get API key → Create API key** and copy it.
3. In your GitHub repo, go to **Settings → Secrets and variables → Actions → New repository secret**.
   - Name: `GEMINI_API_KEY`, Value: paste your key.

*Optional backup:* make a free key at **console.groq.com** and add it as the secret `GROQ_API_KEY`. It's used if Gemini is busy.

### Step 3 — Facebook Page

1. Go to **developers.facebook.com → My Apps → Create App**, choose type **Business**, and give it any name.
2. In the app, open **Tools → Graph API Explorer**.
   - Choose your app.
   - Click **Get Token → Get User Access Token** and tick `pages_show_list`, `pages_read_engagement` and `pages_manage_posts`.
   - Select your Page when Facebook asks, then copy the token.
3. Find your **App ID** and **App Secret** in **App settings → Basic**.
4. On your computer, run:
   ```
   pip install requests
   python tools/get_facebook_token.py APP_ID APP_SECRET THE_TOKEN_YOU_COPIED
   ```
5. Add 2 GitHub secrets: `FB_PAGE_ID` and `FB_PAGE_TOKEN` (the values the script printed).

Because you're an admin of both the app and the Page, you can post to your own Page without app review.

### Step 4 — YouTube

1. Go to **console.cloud.google.com** and create a project.
2. Turn on the API: go to **APIs & Services → Library**, search for **YouTube Data API v3**, and click **Enable**.
3. Set up the consent screen in **OAuth consent screen**:
   - User type: External. Fill in the app name and your email.
   - Add yourself as a test user.
   - Then click **Publish app → In production**.
   - ⚠️ If you leave it in "Testing", the connection expires every 7 days.
4. Create the login file: go to **Credentials → Create credentials → OAuth client ID → Desktop app**, then download the JSON file as `client_secret.json`.
5. On your computer, run:
   ```
   pip install google-auth-oauthlib
   python tools/get_youtube_token.py client_secret.json
   ```
   Pick your channel, then click **Allow**. If Google says "app not verified", click **Advanced → Go to app**. That's normal for your own app.
6. Add 3 GitHub secrets: `YT_CLIENT_ID`, `YT_CLIENT_SECRET` and `YT_REFRESH_TOKEN`.

#### ⚠️ The YouTube audit (important)

YouTube **locks every API-uploaded video to Private** until your Google project passes YouTube's free audit, and **those locked videos can't be unlocked later**. That's why the system starts in **manual mode**:

- Facebook posts go out automatically.
- YouTube videos, thumbnails and the text to copy (`upload_info.txt`) are ready each morning. Download them from GitHub: **Actions → latest run → Artifacts**. Then upload them in **YouTube Studio**, where you can schedule them too. That's about 2 minutes per video.
- Meanwhile, apply for the audit using the **YouTube API Services – Audit and Quota Extension Form** at support.google.com/youtube/contact/yt_api_form. Say you upload your own original animated series to your own channel.
- When you get the approval email, open `config.yaml` and change `mode: "manual"` to `mode: "auto"`. From then on, YouTube is fully automatic too.

Downloads are kept for 1 day, so grab them daily.

### Step 5 — First test run

1. In GitHub, go to **Actions → Daily cartoon episodes → Run workflow**.
2. Set **only** to `2` and **no_upload** to `true`, then click **Run** (makes 1 video + 1 Short).
3. After about 10 minutes, download the video from **Artifacts** and watch it.
4. Happy with it? Do nothing more: it now runs **every day at 3:15 AM India time** (takes about 45–60 minutes) and schedules all 16 posts for 12:00, 2:00, 4:00 and 6:00 pm.

---

## Changing things (in `config.yaml`, no coding needed)

| What | Setting |
|---|---|
| What to make each day | `daily_plan` (videos: story / song / rhymes; shorts: mini / rhyme) |
| Posting times (4 rounds, 2 h apart) | `posting_rounds_ist` |
| Drawing style | `style: "lineart"` (black & white), `"color"` or `"animals"` |
| Longest Short allowed | `shorts: max_seconds` |
| Minimum length | `min_video_seconds` |
| Turn Facebook or YouTube on/off | `enabled: true/false` |
| Add videos to a playlist | `playlist_ids` (copy the ID from the playlist URL) |
| Character voices (pitch/speed) | `voices` |
| Festival stories | add real dates in `data/festivals.yaml` |
| Story topics | edit the list in `factory/themes.py` |

## Try it on your own computer (optional)

```
pip install -r requirements.txt      # also install ffmpeg and espeak-ng
python main.py --demo --only 1 --no-upload    # sample story, no keys needed
python main.py --only 1 --no-upload           # real AI story (set GEMINI_API_KEY first)
```

Videos appear in the `output/` folder.

## If something goes wrong

- Open **Actions → the red ❌ run** and read the last lines.
- **"No story AI worked"**: check the `GEMINI_API_KEY` secret. If Gemini renamed its models, update `gemini_models` in config (the system also tries to find a working model by itself).
- **Facebook error 190**: the token expired. Run Step 3 again.
- **YouTube "invalid_grant"**: the consent screen was left in Testing. Publish it (Step 4.3) and make a new token.
- **Thumbnail not set on YouTube**: verify your channel's phone number at youtube.com/verify.
- If the Microsoft voices are down, the system uses a basic backup voice for that day instead of stopping.

## Growing tips

- Create **playlists** ("Good Habits", "Hindi Kahaniyan") and set `playlist_ids`. Playlists add a lot of watch time.
- Keep the **same posting times** every day; the algorithm learns your schedule.
- Every few weeks, check YouTube Analytics for which topics got the most views, then put more of those topics in `factory/themes.py`.
- Facebook: share each episode to kids' and parenting groups you belong to.
- Shorts and Reels bring the most new viewers; the long videos earn the most. Keep posting both.
