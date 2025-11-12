import streamlit as st
import requests
from datetime import datetime, timedelta

# YouTube API Key
API_KEY = "AIzaSyCykXyEkrZKSYmATGMkHB2xtH_npjBSe30"
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEO_URL = "https://www.googleapis.com/youtube/v3/videos"
YOUTUBE_CHANNEL_URL = "https://www.googleapis.com/youtube/v3/channels"

# Streamlit App Title
st.title("YouTube Greek Mythology Viral Finder 🔱")

# Input Fields
days = st.number_input("Enter Days to Search (1–30):", min_value=1, max_value=30, value=5)

# 🔥 Greek Mythology Viral Topics — Updated Keyword List
keywords = [
    "Zeus vs Kronos Explained", "Typhon vs Zeus", "Greek Mythology Explained",
    "Dark Greek Gods", "The Primordial Gods Explained", "Nyx Goddess of Night",
    "Persephone and Hades Love Story", "Aphrodite and Ares", "Medusa Story Explained",
    "Greek Mythology Documentary", "Chaos and the Titans", "The Titans War",
    "The Fall of Kronos", "Ancient Greek Myths That Terrify Historians",
    "The Real Story of Prometheus", "Hecate Goddess of Magic", "Apollo and Artemis Story",
    "Poseidon’s Revenge", "Athena vs Poseidon", "Greek Mythology Forbidden Love",
    "The Real Story of Pandora’s Box", "Underworld Myths Explained", "Greek Gods Family Tree",
    "Nemesis the Goddess of Revenge", "Forgotten Greek Gods", "Titanomachy Explained",
    "The Real Story of Atlas", "Gaia the Mother of All", "The Children of Nyx",
    "Greek Mythology Horrors", "Zeus’s Darkest Secrets", "Eros and Psyche Tragic Love Story",
    "Real Mythology vs Percy Jackson", "Ancient Greek Myths That Shocked the World"
]

# Fetch Data Button
if st.button("Fetch Data"):
    try:
        # Calculate date range
        start_date = (datetime.utcnow() - timedelta(days=int(days))).isoformat("T") + "Z"
        all_results = []

        for keyword in keywords:
            st.write(f"🔎 Searching for: {keyword}")

            search_params = {
                "part": "snippet",
                "q": keyword,
                "type": "video",
                "order": "viewCount",
                "publishedAfter": start_date,
                "maxResults": 5,
                "key": API_KEY,
            }

            response = requests.get(YOUTUBE_SEARCH_URL, params=search_params)
            data = response.json()

            if "items" not in data or not data["items"]:
                st.warning(f"No videos found for: {keyword}")
                continue

            videos = data["items"]
            video_ids = [v["id"]["videoId"] for v in videos if "id" in v and "videoId" in v["id"]]
            channel_ids = [v["snippet"]["channelId"] for v in videos if "snippet" in v and "channelId" in v["snippet"]]

            if not video_ids or not channel_ids:
                continue

            # Video statistics
            stats_params = {"part": "statistics", "id": ",".join(video_ids), "key": API_KEY}
            stats_response = requests.get(YOUTUBE_VIDEO_URL, params=stats_params)
            stats_data = stats_response.json()

            # Channel statistics
            channel_params = {"part": "statistics", "id": ",".join(channel_ids), "key": API_KEY}
            channel_response = requests.get(YOUTUBE_CHANNEL_URL, params=channel_params)
            channel_data = channel_response.json()

            if "items" not in stats_data or not stats_data["items"]:
                continue
            if "items" not in channel_data or not channel_data["items"]:
                continue

            stats = stats_data["items"]
            channels = channel_data["items"]

            # Combine results
            for video, stat, channel in zip(videos, stats, channels):
                title = video["snippet"].get("title", "N/A")
                description = video["snippet"].get("description", "")[:200]
                video_url = f"https://www.youtube.com/watch?v={video['id']['videoId']}"
                views = int(stat["statistics"].get("viewCount", 0))
                subs = int(channel["statistics"].get("subscriberCount", 0))

                # 🧠 Viral Filter: Smaller channels often go viral unexpectedly
                if subs < 3000 and views > 1000:
                    all_results.append({
                        "Title": title,
                        "Description": description,
                        "URL": video_url,
                        "Views": views,
                        "Subscribers": subs
                    })

        # Display Results
        if all_results:
            st.success(f"🔥 Found {len(all_results)} viral mythology videos!")
            sorted_results = sorted(all_results, key=lambda x: x["Views"], reverse=True)
            for r in sorted_results:
                st.markdown(
                    f"**🎬 Title:** {r['Title']}  \n"
                    f"**📝 Description:** {r['Description']}  \n"
                    f"**🔗 Watch:** [YouTube Link]({r['URL']})  \n"
                    f"**👁 Views:** {r['Views']}  \n"
                    f"**👤 Subscribers:** {r['Subscribers']}"
                )
                st.write("---")
        else:
            st.warning("No suitable viral mythology videos found. Try increasing days or changing keywords.")

    except Exception as e:
        st.error(f"An error occurred: {e}")
