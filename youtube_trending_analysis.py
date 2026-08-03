"""
YouTube Trending Videos — US vs GB
==================================

Exploratory analysis of the "Trending YouTube Video Statistics" dataset
(datasnaek/youtube-new on Kaggle).

Questions answered:
  1. Which channels appear on trending most often?
  2. Which video categories dominate trending?
  3. How long does it take a video to trend after publishing?
  4. How do views, likes and comments relate to each other?
  5. Which words show up most in trending titles?
  6. How do the US and GB differ?

Usage:
    python youtube_trending_analysis.py

Outputs a set of PNG charts into ./figures/ and prints summary tables.
"""

import json
import os
import re
from collections import Counter

import kagglehub
import matplotlib
import pandas as pd

matplotlib.use("Agg")  # write charts to disk instead of opening windows
import matplotlib.pyplot as plt

# --------------------------------------------------------------------------
# Config
# --------------------------------------------------------------------------

REGIONS = ["US", "GB"]
FIG_DIR = "figures"
TOP_N = 10

plt.rcParams.update({
    "figure.figsize": (10, 6),
    "axes.grid": True,
    "grid.alpha": 0.3,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


# --------------------------------------------------------------------------
# Loading & cleaning
# --------------------------------------------------------------------------

def load_region(path, region):
    """Read one region's CSV plus its category-id lookup, return a DataFrame."""
    csv_path = os.path.join(path, f"{region}videos.csv")
    json_path = os.path.join(path, f"{region}_category_id.json")

    # These files are not valid UTF-8, so fall back to latin-1.
    try:
        df = pd.read_csv(csv_path, encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(csv_path, encoding="latin-1")

    with open(json_path, "r", encoding="utf-8") as f:
        categories = {
            int(item["id"]): item["snippet"]["title"]
            for item in json.load(f)["items"]
        }

    df["region"] = region
    df["category"] = df["category_id"].map(categories).fillna("Unknown")
    return df


def clean(df):
    """Parse dates, drop duplicates, add derived columns."""
    # trending_date is stored as yy.dd.mm (day and month are swapped vs. usual)
    df["trending_date"] = pd.to_datetime(df["trending_date"], format="%y.%d.%m")
    df["publish_time"] = pd.to_datetime(df["publish_time"], errors="coerce", utc=True)
    df["publish_date"] = df["publish_time"].dt.tz_localize(None).dt.normalize()

    # A video can trend for several days; keep the last (peak) appearance.
    df = df.sort_values("trending_date").drop_duplicates(
        subset=["video_id", "region"], keep="last"
    )

    df["days_to_trend"] = (df["trending_date"] - df["publish_date"]).dt.days
    df = df[df["days_to_trend"].between(0, 60)]  # drop obvious data errors

    df["like_ratio"] = df["likes"] / (df["likes"] + df["dislikes"]).replace(0, pd.NA)
    df["engagement_rate"] = (df["likes"] + df["comment_count"]) / df["views"]
    return df.reset_index(drop=True)


# --------------------------------------------------------------------------
# Analyses
# --------------------------------------------------------------------------

def top_channels(df):
    print("\n=== Channels with the most trending videos ===")
    for region in REGIONS:
        counts = (
            df[df.region == region]["channel_title"].value_counts().head(TOP_N)
        )
        print(f"\n[{region}]")
        print(counts.to_string())

        fig, ax = plt.subplots()
        counts.sort_values().plot.barh(ax=ax, color="#c0392b")
        ax.set_title(f"Top {TOP_N} channels on trending — {region}")
        ax.set_xlabel("Number of trending videos")
        ax.set_ylabel("")
        fig.tight_layout()
        fig.savefig(f"{FIG_DIR}/top_channels_{region}.png", dpi=150)
        plt.close(fig)


def category_breakdown(df):
    print("\n=== Share of trending videos by category ===")
    share = (
        pd.crosstab(df["category"], df["region"], normalize="columns") * 100
    ).round(1)
    share = share.sort_values(REGIONS[0], ascending=False)
    print(share.head(15).to_string())

    fig, ax = plt.subplots(figsize=(11, 7))
    share.head(12).sort_values(REGIONS[0]).plot.barh(ax=ax)
    ax.set_title("Category share of trending videos (%)")
    ax.set_xlabel("Percent of that region's trending videos")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/category_share.png", dpi=150)
    plt.close(fig)


def time_to_trend(df):
    print("\n=== Days between publishing and trending ===")
    print(df.groupby("region")["days_to_trend"].describe().round(2).to_string())

    fig, ax = plt.subplots()
    for region in REGIONS:
        subset = df[df.region == region]["days_to_trend"]
        ax.hist(subset, bins=range(0, 21), alpha=0.55, label=region)
    ax.set_title("How long it takes a video to reach trending")
    ax.set_xlabel("Days after publishing")
    ax.set_ylabel("Number of videos")
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/days_to_trend.png", dpi=150)
    plt.close(fig)


def views_vs_likes(df):
    print("\n=== Correlation between engagement metrics ===")
    metrics = ["views", "likes", "dislikes", "comment_count"]
    print(df[metrics].corr().round(3).to_string())

    fig, ax = plt.subplots()
    for region, color in zip(REGIONS, ["#2980b9", "#e67e22"]):
        subset = df[df.region == region]
        ax.scatter(subset["views"], subset["likes"], s=6, alpha=0.25,
                   label=region, color=color)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("Views vs. likes (log scale)")
    ax.set_xlabel("Views")
    ax.set_ylabel("Likes")
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/views_vs_likes.png", dpi=150)
    plt.close(fig)


STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "with",
    "is", "it", "at", "by", "from", "my", "you", "your", "i", "we", "this",
    "that", "s", "t", "vs", "ft", "official", "video", "de", "la", "el",
}


def title_words(df, top_n=20):
    """Most frequent words in trending video titles."""
    words = Counter()
    for title in df["title"].dropna():
        for word in re.findall(r"[a-z']+", title.lower()):
            if len(word) > 2 and word not in STOPWORDS:
                words[word] += 1

    common = pd.Series(dict(words.most_common(top_n)))
    print("\n=== Most common words in trending titles ===")
    print(common.to_string())

    fig, ax = plt.subplots()
    common.sort_values().plot.barh(ax=ax, color="#16a085")
    ax.set_title(f"Top {top_n} words in trending video titles")
    ax.set_xlabel("Occurrences")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(f"{FIG_DIR}/title_words.png", dpi=150)
    plt.close(fig)


def region_summary(df):
    print("\n=== Region comparison ===")
    summary = df.groupby("region").agg(
        videos=("video_id", "nunique"),
        median_views=("views", "median"),
        median_likes=("likes", "median"),
        median_comments=("comment_count", "median"),
        median_days_to_trend=("days_to_trend", "median"),
        mean_engagement_rate=("engagement_rate", "mean"),
    ).round(4)
    print(summary.to_string())
    summary.to_csv("region_summary.csv")


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main():
    os.makedirs(FIG_DIR, exist_ok=True)

    path = kagglehub.dataset_download("datasnaek/youtube-new")
    print(f"Dataset downloaded to: {path}")

    df = pd.concat([load_region(path, r) for r in REGIONS], ignore_index=True)
    df = clean(df)
    print(f"\nLoaded {len(df):,} unique trending videos across {REGIONS}.")

    region_summary(df)
    top_channels(df)
    category_breakdown(df)
    time_to_trend(df)
    views_vs_likes(df)
    title_words(df)

    print(f"\nDone. Charts written to ./{FIG_DIR}/")


if __name__ == "__main__":
    main()