import streamlit as st
import requests
import json
import re
import pandas as pd
import plotly.express as px
import google.generativeai as genai

# =========================
# CONFIG
# =========================
genai.configure(api_key="YOUR_GEMINI_API_KEY")
model = genai.GenerativeModel("gemini-2.5-flash")

st.set_page_config(
    page_title="AI Profile Analyzer",
    layout="wide",
    page_icon="🤖"
)

st.title("🤖 AI GitHub + Kaggle Profile Analyzer")


# =========================
# CLEAN JSON EXTRACTOR
# =========================
def clean_json(text):
    text = text.replace("```json", "").replace("```", "")
    match = re.search(r"\{.*\}", text, re.DOTALL)
    return match.group(0) if match else text


# =========================
# GITHUB FETCH
# =========================
def get_github(username):
    user = requests.get(f"https://api.github.com/users/{username}").json()
    repos = requests.get(
        f"https://api.github.com/users/{username}/repos").json()

    if "message" in user:
        return None

    languages = {}
    top_repos = []

    for r in repos[:10]:
        top_repos.append({
            "name": r["name"],
            "stars": r["stargazers_count"],
            "forks": r["forks_count"]
        })

        lang_data = requests.get(r["languages_url"]).json()
        for k, v in lang_data.items():
            languages[k] = languages.get(k, 0) + v

    return {
        "name": user.get("name"),
        "bio": user.get("bio"),
        "followers": user.get("followers"),
        "following": user.get("following"),
        "public_repos": user.get("public_repos"),
        "top_languages": list(languages.keys()),
        "top_repos": top_repos
    }


# =========================
# KAGGLE FETCH (IMPROVED)
# =========================
def get_kaggle(username):
    url = f"https://www.kaggle.com/{username}"

    try:
        html = requests.get(url).text

        # very light extraction (Kaggle is JS-heavy, so we keep basic info)
        return {
            "profile_url": url,
            "raw_preview": html[:1000]
        }

    except:
        return {
            "profile_url": url,
            "raw_preview": "Unable to fetch"
        }


# =========================
# AI ANALYSIS
# =========================
def analyze(github, kaggle):

    prompt = f"""
Return ONLY valid JSON.

Candidate Profile:

GitHub:
{github}

Kaggle:
{kaggle}

JSON format:
{{
  "overall_score": number,
  "experience_level": "Beginner | Intermediate | Advanced",
  "summary": "string",
  "strengths": ["string"],
  "weaknesses": ["string"],
  "job_roles": ["string"],
  "ratings": {{
    "programming": number,
    "ml": number,
    "data_science": number,
    "portfolio": number
  }}
}}
"""

    res = model.generate_content(prompt)
    return clean_json(res.text)


# =========================
# UI INPUT
# =========================
col1, col2 = st.columns(2)

with col1:
    github_user = st.text_input("GitHub Username").strip()
with col2:
    kaggle_user = st.text_input("Kaggle Username").strip()

analyze_btn = st.button("🚀 Analyze Profile")


# =========================
# RUN APP
# =========================
if analyze_btn:

    if not github_user:
        st.error("Enter GitHub username")
        st.stop()

    with st.spinner("Fetching GitHub data..."):
        github = get_github(github_user)

    with st.spinner("Fetching Kaggle data..."):
        kaggle = get_kaggle(kaggle_user)

    if not github:
        st.error("GitHub user not found OR API failed")

        st.write("Check:")
        st.write("- Username spelling")
        st.write("- Internet connection")
        st.write("- GitHub API rate limit (try again after 1 min)")

        st.stop()

    with st.spinner("AI analyzing profile..."):
        result = analyze(github, kaggle)

    try:
        data = json.loads(result)
    except:
        st.error("AI response parsing failed")
        st.code(result)
        st.stop()

    # =========================
    # DASHBOARD UI
    # =========================

    st.divider()
    st.subheader("📊 Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric("Overall Score", data.get("overall_score", 0))
    c2.metric("Experience", data.get("experience_level", "N/A"))
    c3.metric("Repos", github["public_repos"])

    # =========================
    # SUMMARY
    # =========================
    st.subheader("📝 Summary")

    st.markdown(
        f"""
        <div style="
            padding:15px;
            border-radius:10px;
            background:#111;
            border-left:5px solid #4CAF50;
        ">
        {data.get("summary", "")}
        </div>
        """,
        unsafe_allow_html=True
    )

    # =========================
    # RATINGS CHART
    # =========================
    st.subheader("📈 Skill Ratings")

    ratings = data.get("ratings", {})

    df = pd.DataFrame({
        "Skill": list(ratings.keys()),
        "Score": list(ratings.values())
    })

    fig = px.bar(
        df,
        x="Skill",
        y="Score",
        text="Score",
        color="Score",
        color_continuous_scale="Viridis"
    )

    st.plotly_chart(fig, use_container_width=True)

    # =========================
    # TABS
    # =========================
    tab1, tab2, tab3, tab4 = st.tabs([
        "💪 Strengths",
        "⚠ Weaknesses",
        "🎯 Roles",
        "🌐 Kaggle"
    ])

    with tab1:
        for s in data.get("strengths", []):
            st.success(s)

    with tab2:
        for w in data.get("weaknesses", []):
            st.warning(w)

    with tab3:
        for r in data.get("job_roles", []):
            st.info(r)

    with tab4:
        st.markdown("### Kaggle Profile")
        st.write(kaggle["profile_url"])
        st.caption("Raw preview (Kaggle is JS-rendered, limited scraping):")
        st.code(kaggle["raw_preview"][:500])
