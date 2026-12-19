"""
Upload to YouTube with the official YouTube Data API v3.
Needs env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (see SETUP.md).
"""
import os


def _service():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    creds = Credentials(None,
                        refresh_token=os.environ["YT_REFRESH_TOKEN"],
                        client_id=os.environ["YT_CLIENT_ID"],
                        client_secret=os.environ["YT_CLIENT_SECRET"],
                        token_uri="https://oauth2.googleapis.com/token",
                        scopes=["https://www.googleapis.com/auth/youtube.upload",
                                "https://www.googleapis.com/auth/youtube"])
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def upload(video_path, thumb_path, meta, publish_at_utc, cfg, lang):
    """thumb_path=None for Shorts (YouTube picks a frame)."""
    """publish_at_utc: datetime (UTC) or None to publish right away."""
    from googleapiclient.http import MediaFileUpload
    yt = _service()
    status = {"selfDeclaredMadeForKids": bool(cfg["youtube"]["made_for_kids"]),
              "embeddable": True, "license": "youtube"}
    if publish_at_utc is not None:
        status["privacyStatus"] = "private"
        status["publishAt"] = publish_at_utc.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    else:
        status["privacyStatus"] = "public"
    body = {
        "snippet": {
            "title": meta["youtube_title"][:100],
            "description": meta["description_full"][:4900],
            "tags": meta["tags"][:30],
            "categoryId": cfg["youtube"]["category_id"],
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": status,
    }
    media = MediaFileUpload(video_path, chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk(num_retries=5)
    vid = resp["id"]
    print(f"   YouTube uploaded: https://youtu.be/{vid}")
    try:   # custom thumbnails need a phone-verified channel
        if not thumb_path:
            raise StopIteration
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(thumb_path, mimetype="image/jpeg")).execute()
    except StopIteration:
        pass
    except Exception as e:
        print("   (thumbnail not set - verify your channel phone number to enable):", str(e)[:150])
    name = cfg["youtube"].get("playlist_name")
    if name:
        try:
            pl = None
            for it in yt.playlists().list(part="snippet", mine=True, maxResults=50).execute().get("items", []):
                if it["snippet"]["title"] == name:
                    pl = it["id"]
            if not pl:
                pl = yt.playlists().insert(part="snippet,status", body={
                    "snippet": {"title": name, "description": "Calm, simple life lessons."},
                    "status": {"privacyStatus": "public"}}).execute()["id"]
            yt.playlistItems().insert(part="snippet", body={"snippet": {
                "playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
        except Exception as e:
            print("   playlist add failed:", str(e)[:150])
    return vid
