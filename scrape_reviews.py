# Scrapes recent Google Play reviews for a few apps and saves them to one CSV
# Run: python3 scrape_reviews.py
# Output: data/raw/google_play_reviews.csv (no usernames or review IDs saved)

import os
import time

import pandas as pd
from google_play_scraper import Sort, reviews

# app name -> Play Store ID (the "id=" part of the store link)
APPS = {
    "Spotify": "com.spotify.music",
    "Duolingo": "com.duolingo",
    "Instagram": "com.instagram.android",
    "TikTok": "com.zhiliaoapp.musically",
    "Netflix": "com.netflix.mediaclient",
    "Uber": "com.ubercab",
    "Discord": "com.discord",
    "WhatsApp": "com.whatsapp",
}

REVIEWS_PER_APP = 1500
LANG = "en"
COUNTRY = "us"
DELAY_SECONDS = 2

# save next to this file so it doesn't matter where the terminal is
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(PROJECT_DIR, "data", "raw", "google_play_reviews.csv")

rows = []
for app_name, app_id in APPS.items():
    print(f"Downloading {app_name} ...", end=" ", flush=True)
    try:
        result, _ = reviews(
            app_id,
            lang=LANG,
            country=COUNTRY,
            sort=Sort.NEWEST,
            count=REVIEWS_PER_APP,
        )
    except Exception as e:
        print(f"FAILED ({e})")
        continue

    for r in result:
        rows.append({
            "app": app_name,
            "app_id": app_id,
            "date": r.get("at"),
            "stars": r.get("score"),
            "review": r.get("content"),
            "thumbs_up": r.get("thumbsUpCount"),
            "app_version": r.get("reviewCreatedVersion") or r.get("appVersion"),
            "dev_reply": r.get("replyContent"),
        })
    print(f"{len(result)} reviews")
    time.sleep(DELAY_SECONDS)

df = pd.DataFrame(rows)

# drop empty reviews
df = df.dropna(subset=["review"])
df = df[df["review"].str.strip() != ""]

os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
df.to_csv(OUTPUT, index=False)

print(f"\nSaved {len(df)} reviews to {OUTPUT}")
print(df.groupby("app")["stars"].agg(["count", "mean"]).round(2))
