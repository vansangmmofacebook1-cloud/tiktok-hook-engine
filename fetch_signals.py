import re
import xml.etree.ElementTree as ET
import requests


RSS_FEEDS = [
    ("TAI_CHINH", "https://vnexpress.net/rss/kinh-doanh.rss"),
    ("TAI_CHINH", "https://cafef.vn/thi-truong-chung-khoan.rss"),
    ("TAI_CHINH", "https://dantri.com.vn/rss/kinh-doanh.rss"),
    ("SUC_KHOE", "https://vnexpress.net/rss/suc-khoe.rss"),
    ("SUC_KHOE", "https://dantri.com.vn/rss/suc-khoe.rss"),
    ("MOI_QUAN_HE", "https://vnexpress.net/rss/tam-su.rss"),
    ("MOI_QUAN_HE", "https://dantri.com.vn/rss/tinh-yeu-gioi-tinh.rss"),
]

GOOGLE_TRENDS_RSS = "https://trends.google.com/trending/rss?geo=VN"

REDDIT_FEEDS = [
    ("TAI_CHINH", "https://www.reddit.com/r/personalfinance/hot.json?limit=8"),
    ("MOI_QUAN_HE", "https://www.reddit.com/r/relationships/hot.json?limit=8"),
    ("SUC_KHOE", "https://www.reddit.com/r/getdisciplined/hot.json?limit=8"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15",
    "Accept": "application/json, text/xml, application/xml, */*",
}


def clean_html(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _fetch_rss_list(feeds: list[tuple[str, str]], limit_per_feed: int = 4, timeout: int = 8) -> list[dict]:
    items_out = []
    for pillar, url in feeds:
        try:
            resp = requests.get(url, headers=HEADERS, timeout=timeout)
            resp.raise_for_status()
            root = ET.fromstring(resp.content)
            for item in root.findall(".//item")[:limit_per_feed]:
                title = clean_html(item.findtext("title", ""))
                if title:
                    items_out.append({
                        "source": "RSS",
                        "pillar": pillar,
                        "headline": title,
                    })
        except Exception:
            continue
    return items_out


def _fetch_google_trends(limit: int = 8, timeout: int = 8) -> list[dict]:
    items_out = []
    try:
        resp = requests.get(GOOGLE_TRENDS_RSS, headers=HEADERS, timeout=timeout)
        resp.raise_for_status()
        root = ET.fromstring(resp.content)
        for item in root.findall(".//item")[:limit]:
            title = clean_html(item.findtext("title", ""))
            if title:
                items_out.append({
                    "source": "GOOGLE_TRENDS_VN",
                    "pillar": "CHUNG",
                    "headline": title,
                })
    except Exception:
        pass
    return items_out


def _fetch_reddit_signals(timeout: int = 8) -> list[dict]:
    items_out = []
    reddit_headers = {
        "User-Agent": "python:tiktok-hook-engine:v1.0 (by /u/sang_behavior_lab)",
    }
    for pillar, url in REDDIT_FEEDS:
        try:
            resp = requests.get(url, headers=reddit_headers, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            posts = data.get("data", {}).get("children", [])
            for post in posts:
                title = clean_html(post.get("data", {}).get("title", ""))
                if title:
                    items_out.append({
                        "source": "REDDIT",
                        "pillar": pillar,
                        "headline": title,
                    })
        except Exception:
            continue
    return items_out


def fetch_daily_signals(limit_per_feed: int = 4) -> list[dict]:
    signals = []
    signals.extend(_fetch_rss_list(RSS_FEEDS, limit_per_feed=limit_per_feed))
    signals.extend(_fetch_google_trends(limit=8))
    signals.extend(_fetch_reddit_signals())
    return signals
