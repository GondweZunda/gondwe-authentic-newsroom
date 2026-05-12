import streamlit as st
import google.generativeai as genai
from textblob import TextBlob
import re

# PAGE SETUP
st.set_page_config(
    page_title="Authentic Newsroom",
    page_icon="📰",
    layout="wide"
)

# COLORS
SKY_BLUE = "#415A77"
SOFT_GRAY = "#F5F7FA"
WHITE = "#FFFFFF"
BLACK = "#000000"
LIGHT_BLUE = "#E8EEF5"

# CUSTOM CSS
st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {SOFT_GRAY};
        color: {BLACK};
    }}

    h1, h2, h3, h4, h5, h6, p, label, span, div {{
        color: {BLACK};
    }}

    .main-header {{
        background-color: {LIGHT_BLUE};
        border-left: 10px solid {SKY_BLUE};
        padding: 30px;
        border-radius: 18px;
        margin-bottom: 25px;
        box-shadow: 0px 4px 12px rgba(0,0,0,0.08);
    }}

    .main-header h1 {{
        color: {BLACK};
        font-size: 42px;
        margin-bottom: 10px;
    }}

    .main-header p {{
        color: {BLACK};
        font-size: 18px;
        line-height: 1.6;
    }}

    .section-card {{
        background-color: {WHITE};
        border: 1px solid #d9e1ea;
        border-top: 6px solid {SKY_BLUE};
        border-radius: 16px;
        padding: 24px;
        margin-top: 20px;
        margin-bottom: 20px;
        box-shadow: 0px 3px 10px rgba(0,0,0,0.05);
    }}

    .stButton > button {{
        background-color: {SKY_BLUE};
        color: white;
        border-radius: 12px;
        padding: 12px 24px;
        font-weight: 700;
        border: none;
        font-size: 16px;
    }}

    .stButton > button:hover {{
        background-color: #334861;
        color: white;
    }}

    .stTextInput input,
    .stTextArea textarea {{
        background-color: {WHITE};
        color: {BLACK};
        border-radius: 10px;
        border: 1px solid #c9d3df;
    }}

    .stSelectbox div {{
        color: {BLACK};
    }}

    .stProgress > div > div > div > div {{
        background-color: {SKY_BLUE};
    }}

    .score-box {{
        background-color: {LIGHT_BLUE};
        border-left: 6px solid {SKY_BLUE};
        border-radius: 12px;
        padding: 14px;
        margin-bottom: 10px;
        color: {BLACK};
        font-weight: 700;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# HEADER
st.markdown(
    """
    <div class="main-header">
        <h1>📰 Authentic Newsroom</h1>
        <p>
        A journalism analysis tool for evaluating news values, audience fit,
        sentiment, decolonial awareness, fact-checking needs, and audience-specific rewrites.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# LOAD GEMINI API KEY
try:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
    model = genai.GenerativeModel("gemini-2.0-flash")
except Exception:
    st.error("Missing GEMINI_API_KEY in .streamlit/secrets.toml")
    st.stop()

# ABOUT SECTION
with st.expander("ℹ️ What this app does"):
    st.write(
        """
        Authentic Newsroom helps journalists and journalism students evaluate whether a story is
        newsworthy, audience-appropriate, and ready for publication.

        The app analyzes:

        - Timeliness
        - Proximity
        - Impact
        - Prominence
        - Conflict
        - Novelty
        - Human Interest
        - Currency
        - Sentiment
        - Decolonial awareness
        - Fact-checking needs
        - Audience-specific rewriting
        """
    )

# STORY INFORMATION
st.subheader("📝 Story Information")

col1, col2 = st.columns(2)

with col1:
    story_location = st.text_input(
        "Location of the story",
        placeholder="Example: San Bernardino, California"
    )

    audience_type = st.selectbox(
        "Audience Type",
        [
            "General Community",
            "Students",
            "Elite / Policymakers",
            "Local Residents",
            "Diaspora Audience",
            "Academic Audience",
            "Government Officials"
        ]
    )

with col2:
    story_category = st.selectbox(
        "News Story Category",
        [
            "Hard News",
            "Feature Story",
            "Op-Ed",
            "Investigative Story",
            "Data-Driven Story"
        ]
    )

    publication_goal = st.selectbox(
        "Publication Goal",
        [
            "Inform",
            "Explain",
            "Investigate",
            "Persuade",
            "Humanize an issue",
            "Hold power accountable"
        ]
    )

story = st.text_area(
    "Paste your story below",
    height=350,
    placeholder="Paste the full news story here..."
)

st.markdown('</div>', unsafe_allow_html=True)

# GEMINI FUNCTION
def ask_gemini(prompt):
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error: {e}"

# SCORE EXTRACTOR
def extract_score(text, label):
    pattern = rf"{label}[^0-9]*(\d{{1,3}})"
    match = re.search(pattern, text, re.IGNORECASE)

    if match:
        score = int(match.group(1))
        return max(0, min(score, 100))

    return 0

# ANALYZE
if st.button("🔍 Analyze Story", use_container_width=True):

    if not story.strip():
        st.warning("Please paste a story.")
        st.stop()

    if not story_location.strip():
        st.warning("Please enter the story location.")
        st.stop()

    with st.spinner("Analyzing story..."):

        # SENTIMENT ANALYSIS
        sentiment = TextBlob(story).sentiment
        polarity = sentiment.polarity

        if polarity > 0.1:
            sentiment_label = "Positive"
        elif polarity < -0.1:
            sentiment_label = "Negative"
        else:
            sentiment_label = "Neutral"

        # NEWS VALUES PROMPT
        news_values_prompt = f"""
        You are a journalism professor evaluating a student news story.

        Analyze the story using these eight news values.

        For each value:
        - Give a percentage score from 0 to 100
        - Briefly explain the score

        Use this exact format:

        Timeliness: 80
        Explanation: ...

        Proximity: 70
        Explanation: ...

        Impact: 60
        Explanation: ...

        Prominence: 40
        Explanation: ...

        Conflict: 50
        Explanation: ...

        Novelty: 30
        Explanation: ...

        Human Interest: 75
        Explanation: ...

        Currency: 65
        Explanation: ...

        Definitions:

        Timeliness: Recency. Events that happened recently or are happening now.
        Proximity: Closeness. How relevant the story is to the audience's community.
        Impact: Consequence. How many people are affected and how serious the effects are.
        Prominence: Celebrity or institutional importance. Whether powerful or well-known people or institutions are involved.
        Conflict: Struggle, disagreement, debate, or opposing forces.
        Novelty: Oddity or unusualness. Whether the story is surprising or unexpected.
        Human Interest: Emotional appeal, personal experience, loss, struggle, achievement, or inspiration.
        Currency: Connection to a larger ongoing public conversation or trend.

        Story location: {story_location}
        Audience type: {audience_type}
        Story category: {story_category}
        Publication goal: {publication_goal}

        Story:
        {story}
        """

        news_values_result = ask_gemini(news_values_prompt)

        # EDITORIAL ANALYSIS PROMPT
        analysis_prompt = f"""
        You are a journalism professor and newsroom editor.

        Analyze this story for the selected audience and category.

        Story location: {story_location}
        Audience type: {audience_type}
        Story category: {story_category}
        Publication goal: {publication_goal}

        Provide the following sections:

        1. Brief Summary of the Story
        2. Audience Fit Analysis
        3. Strengths of the Story
        4. Weaknesses or Missing Elements
        5. Decolonial Awareness Analysis
        6. Fact-Checking Suggestions
        7. Suggested Headline
        8. Suggested Lead
        9. Suggested Rewrite for This Audience

        Make the rewrite appropriate for:
        - Audience: {audience_type}
        - Story category: {story_category}
        - Location: {story_location}

        Story:
        {story}
        """

        full_analysis = ask_gemini(analysis_prompt)

    # DISPLAY NEWS VALUE SCORES
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("📊 News Values Percentage Scores")

    values = {
        "Timeliness": extract_score(news_values_result, "Timeliness"),
        "Proximity": extract_score(news_values_result, "Proximity"),
        "Impact": extract_score(news_values_result, "Impact"),
        "Prominence": extract_score(news_values_result, "Prominence"),
        "Conflict": extract_score(news_values_result, "Conflict"),
        "Novelty": extract_score(news_values_result, "Novelty"),
        "Human Interest": extract_score(news_values_result, "Human Interest"),
        "Currency": extract_score(news_values_result, "Currency")
    }

    for value, score in values.items():
        st.markdown(
            f"""
            <div class="score-box">
                {value}: {score}%
            </div>
            """,
            unsafe_allow_html=True
        )
        st.progress(score / 100)

    st.markdown('</div>', unsafe_allow_html=True)

    # NEWS VALUES EXPLANATION
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("🧾 News Values Explanation")
    st.write(news_values_result)
    st.markdown('</div>', unsafe_allow_html=True)

    # SENTIMENT
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("😊 Sentiment Analysis")
    st.write(f"Sentiment: **{sentiment_label}**")
    st.write(f"Polarity Score: **{round(polarity, 2)}**")
    st.markdown('</div>', unsafe_allow_html=True)

    # FULL EDITORIAL ANALYSIS
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("🧠 Editorial Analysis and Audience Rewrite")
    st.write(full_analysis)
    st.markdown('</div>', unsafe_allow_html=True)

    st.success("✅ Analysis Complete!")
st.markdown("---")

st.markdown(
    """
    <div style='text-align: center; color: #555555; padding-top: 15px; padding-bottom: 10px; font-size: 14px; line-height: 1.7;'>
        © 2026 Dr. Gregory Gondwe. All Rights Reserved.<br>
        <strong>Authentic Newsroom™</strong> — AI-Assisted Journalism Analysis, Audience Evaluation, and News Values Assessment Platform.<br>
        Developed for journalism education, newsroom training, media ethics, and research on AI-mediated communication.<br>
        Unauthorized reproduction, redistribution, or modification of this software, analytical framework, or interface design without permission is prohibited.
    </div>
    """,
    unsafe_allow_html=True
)