import json
import os
from pathlib import Path

import streamlit as st

from recommender import rank_resources
from youtube_fetch import search_youtube


@st.cache_data
def load_catalog():
    return json.loads(Path(__file__).with_name("catalog.json").read_text(encoding="utf-8"))


@st.cache_data(ttl=600, max_entries=256, show_spinner=False)
def cached_video_search(topic, api_key):
    return search_youtube(topic, api_key)


def show_results(topic, resources, source=None):
    if source:
        st.subheader(source)
    results = rank_resources(topic, resources)
    if not results:
        st.info("No matching resources. Try a broader topic such as Python or machine learning.")
        return
    for resource, _ in results[:8]:
        st.link_button(resource["title"], resource["url"])


st.set_page_config(page_title="Learning Resource Recommender", page_icon="📚")
st.title("Find something worth learning")
st.write("Search a curated catalog of programming, data science, and machine learning resources.")
with st.form("search"):
    query = st.text_input("What do you want to learn?", placeholder="Python data analysis", max_chars=120)
    submitted = st.form_submit_button("Find resources", type="primary")
if submitted:
    topic = query.strip()
    if not topic:
        st.info("Enter a topic to see recommendations.")
    else:
        show_results(topic, load_catalog(), "Curated resources")
        api_key = os.getenv("YOUTUBE_API_KEY")
        if api_key:
            try:
                videos = cached_video_search(" ".join(topic.lower().split()), api_key)
            except (OSError, ValueError):
                st.warning("YouTube results are temporarily unavailable. Curated resources are still available.")
            else:
                show_results(topic, videos, "YouTube tutorials")
