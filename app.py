import os
import json
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# -----------------------------
# Configuration
# -----------------------------

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    st.error("OPENAI_API_KEY is missing. Add it to your .env file.")
    st.stop()

client = OpenAI(api_key=api_key)

# -----------------------------
# Page Configuration
# -----------------------------

st.set_page_config(
    page_title="AI Meeting Assistant",
    page_icon="🎙️",
    layout="wide"
)

# -----------------------------
# Styling
# -----------------------------

st.markdown("""
<style>

.main {
    background-color: #f8fafc;
}

.title {
    font-size: 42px;
    font-weight: 800;
    color: #111827;
}

.subtitle {
    color: #6b7280;
    font-size: 18px;
    margin-bottom: 30px;
}

.card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #e5e7eb;
    margin-bottom: 15px;
}

.high {
    color: #dc2626;
    font-weight: bold;
}

.medium {
    color: #d97706;
    font-weight: bold;
}

.low {
    color: #16a34a;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------
# Header
# -----------------------------

st.markdown(
    '<div class="title">🎙️ AI Meeting Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Turn long meeting conversations into clear, actionable insights.'
    '</div>',
    unsafe_allow_html=True
)

# -----------------------------
# Sidebar
# -----------------------------

with st.sidebar:

    st.header("⚙️ Settings")

    language = st.selectbox(
        "Output Language",
        [
            "English",
            "Hindi",
            "Spanish",
            "French"
        ]
    )

    st.info(
        "Paste a meeting transcript and let AI "
        "extract the important information."
    )

# -----------------------------
# Input
# -----------------------------

st.subheader("📝 Meeting Transcript")

default_text = """Rahul: Good morning everyone. We need to finalize the
launch plan for our new application.

Priya: I think we should launch on September 15.

Rahul: That works for me. Priya, can you prepare the social media campaign?

Priya: Yes. I'll have the campaign ready by September 8.

Amit: I'll prepare the final product documentation.

Rahul: Great. Please finish the documentation by September 5.

Priya: Should we have another meeting before launch?

Rahul: Yes. Let's meet again on September 10 at 3 PM.

Amit: Sounds good."""

transcript = st.text_area(
    "Paste your transcript here:",
    value=default_text,
    height=300
)

# -----------------------------
# Analyze Button
# -----------------------------

analyze = st.button(
    "✨ Analyze Meeting",
    type="primary",
    use_container_width=True
)

# -----------------------------
# AI Analysis
# -----------------------------

if analyze:

    if not transcript.strip():
        st.warning("Please enter a meeting transcript.")
        st.stop()

    with st.spinner("🤖 AI is analyzing the meeting..."):

        prompt = f"""
You are an expert AI Meeting Assistant.

Analyze the following meeting transcript.

Return ONLY valid JSON.

Do not invent information.

Extract:

1. A concise meeting summary.
2. Important discussion topics.
3. Key decisions.
4. Action items.
5. Person responsible for each action item.
6. Deadlines.
7. Meetings/events mentioned.
8. Overall sentiment.
9. A professional follow-up email.

Output language: {language}

Use exactly this JSON structure:

{{
    "summary": "",
    "topics": [],
    "decisions": [],
    "action_items": [
        {{
            "task": "",
            "assignee": "",
            "deadline": ""
        }}
    ],
    "events": [
        {{
            "event": "",
            "date": "",
            "time": "",
            "location": ""
        }}
    ],
    "sentiment": "",
    "follow_up_email": {{
        "subject": "",
        "body": ""
    }}
}}

MEETING TRANSCRIPT:

{transcript}
"""

        try:

            response = client.responses.create(
                model="gpt-5-mini",
                input=prompt
            )

            result_text = response.output_text

            # Remove accidental markdown fences
            result_text = result_text.replace(
                "```json", ""
            ).replace(
                "```", ""
            ).strip()

            result = json.loads(result_text)

        except json.JSONDecodeError:
            st.error(
                "The AI returned an invalid JSON response. "
                "Please try again."
            )
            st.stop()

        except Exception as e:
            st.error(f"Something went wrong: {e}")
            st.stop()

    # -----------------------------
    # Summary
    # -----------------------------

    st.divider()

    st.subheader("📋 Meeting Summary")

    st.markdown(
        f"""
        <div class="card">
        {result["summary"]}
        </div>
        """,
        unsafe_allow_html=True
    )

    # -----------------------------
    # Topics + Sentiment
    # -----------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("📌 Topics")

        for topic in result["topics"]:
            st.write(f"• {topic}")

    with col2:

        st.subheader("😊 Sentiment")

        st.info(result["sentiment"])

    # -----------------------------
    # Decisions
    # -----------------------------

    st.subheader("🎯 Key Decisions")

    if result["decisions"]:

        for decision in result["decisions"]:
            st.success(decision)

    else:
        st.write("No major decisions detected.")

    # -----------------------------
    # Action Items
    # -----------------------------

    st.subheader("✅ Action Items")

    action_items = result.get("action_items", [])

    if action_items:

        for item in action_items:

            task = item.get("task", "Unknown task")
            assignee = item.get("assignee", "Unassigned")
            deadline = item.get("deadline", "No deadline")

            st.markdown(
                f"""
                <div class="card">

                <strong>Task:</strong> {task}<br><br>

                <strong>👤 Assigned to:</strong> {assignee}<br>

                <strong>⏰ Deadline:</strong> {deadline}

                </div>
                """,
                unsafe_allow_html=True
            )

    else:
        st.write("No action items detected.")

    # -----------------------------
    # Events
    # -----------------------------

    st.subheader("📅 Calendar Events")

    events = result.get("events", [])

    if events:

        for event in events:

            st.markdown(
                f"""
                <div class="card">

                <strong>📅 {event.get("event", "Meeting")}</strong><br>

                Date: {event.get("date", "Not specified")}<br>

                Time: {event.get("time", "Not specified")}<br>

                Location: {event.get("location", "Not specified")}

                </div>
                """,
                unsafe_allow_html=True
            )

    else:
        st.write("No calendar events detected.")

    # -----------------------------
    # Follow-up Email
    # -----------------------------

    st.subheader("📧 AI Follow-up Email")

    email = result.get("follow_up_email", {})

    st.text_input(
        "Subject",
        value=email.get("subject", "")
    )

    st.text_area(
        "Email Body",
        value=email.get("body", ""),
        height=250
    )

    # -----------------------------
    # Download JSON
    # -----------------------------

    st.download_button(
        label="⬇️ Download Analysis",
        data=json.dumps(
            result,
            indent=2,
            ensure_ascii=False
        ),
        file_name="meeting_analysis.json",
        mime="application/json"
    )