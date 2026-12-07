import os
import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="AI Learning Roadmap Generator",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
<style>
.main-title {text-align:center; font-size:2.5rem; font-weight:700; margin-bottom:.2rem;}
.sub-title {text-align:center; color:#777; margin-bottom:2rem;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">🎓 AI Learning Roadmap Generator</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Create a personalized learning plan based on your goals, current level, and available time.</div>', unsafe_allow_html=True)

# Read the API key from the environment or Streamlit secrets.
api_key = os.getenv("GROQ_API_KEY")
try:
    if not api_key:
        api_key = st.secrets.get("GROQ_API_KEY")
except Exception:
    pass

client = Groq(api_key=api_key) if api_key else None
MODEL_NAME = "openai/gpt-oss-120b"


def calculate_study_hours(duration, custom_duration, custom_unit, daily_hours):
    if duration == "Custom":
        if custom_unit == "Days":
            total_days = custom_duration
        elif custom_unit == "Weeks":
            total_days = custom_duration * 7
        else:
            total_days = custom_duration * 30
    else:
        duration_days = {
            "1 Month": 30,
            "3 Months": 90,
            "6 Months": 180,
            "12 Months": 360
        }
        total_days = duration_days[duration]

    total_hours = total_days * daily_hours
    return total_days, total_hours


def create_prompt(skill, level, total_days, daily_hours, total_hours):
    return f"""
Act as an experienced learning and career advisor.

Create a practical, personalized learning roadmap for: {skill}

Learner information:
- Current knowledge level: {level}
- Total learning duration: {total_days} days
- Daily study time: {daily_hours} hours
- Total available study time: approximately {total_hours} hours

Instructions:
1. Adapt the roadmap to the learner's current level.
2. Divide the plan into clear phases with realistic time allocations.
3. Include topics and subtopics for every phase.
4. Explain the learning objectives of each phase.
5. Include practical exercises and hands-on activities.
6. Include projects that gradually increase in difficulty.
7. Suggest useful resources such as documentation, books, courses,
   and practice websites. Do not invent URLs; if unsure, give the resource name.
8. Provide a weekly study structure that fits the available daily hours.
9. Include a final project or assessment.
10. Explain what the learner should be able to do after completing the roadmap.

Keep the roadmap realistic and achievable within the available time.
Do not assume the learner can study more hours than stated.
Use clear headings, bullet points, and tables where useful.
"""


def generate_roadmap(skill, level, duration, custom_duration, custom_unit, daily_hours):
    if not skill.strip():
        raise ValueError("Please enter the skill you want to learn.")
    if len(skill) > 100:
        raise ValueError("Please enter a shorter skill name.")
    if daily_hours <= 0 or daily_hours > 16:
        raise ValueError("Daily study hours must be between 0.5 and 16.")

    total_days, total_hours = calculate_study_hours(
        duration, custom_duration, custom_unit, daily_hours
    )

    if total_days < 1 or total_days > 3650:
        raise ValueError("Please choose a duration between 1 day and 10 years.")

    prompt = create_prompt(skill, level, total_days, daily_hours, total_hours)

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful educational advisor who creates "
                    "clear, realistic, personalized learning roadmaps."
                )
            },
            {"role": "user", "content": prompt}
        ],
        max_completion_tokens=4096
    )

    return response.choices[0].message.content, total_days, total_hours


with st.form("roadmap_form"):
    st.subheader("Tell us about your learning goal")

    skill = st.text_input(
        "What skill do you want to learn?",
        placeholder="For example: Python, Machine Learning, Web Development"
    )

    level = st.selectbox(
        "What is your current level?",
        ["Beginner", "Intermediate", "Good Knowledge"]
    )

    duration = st.selectbox(
        "How long do you want to spend learning?",
        ["1 Month", "3 Months", "6 Months", "12 Months", "Custom"]
    )

    custom_duration = 1
    custom_unit = "Months"

    if duration == "Custom":
        custom_duration = st.number_input(
            "Enter your learning duration",
            min_value=1,
            max_value=3650,
            value=1,
            step=1
        )
        custom_unit = st.selectbox("Duration unit", ["Days", "Weeks", "Months"])

    daily_hours = st.slider(
        "How many hours can you study each day?",
        min_value=0.5,
        max_value=12.0,
        value=2.0,
        step=0.5
    )

    submitted = st.form_submit_button(
        "Generate My Learning Roadmap",
        use_container_width=True
    )


if submitted:
    if not client:
        st.error(
            "Groq API key not found. Add GROQ_API_KEY to your environment "
            "or Streamlit secrets, then restart the app."
        )
    else:
        try:
            with st.spinner("Creating your personalized learning roadmap..."):
                roadmap, total_days, total_hours = generate_roadmap(
                    skill, level, duration, custom_duration, custom_unit, daily_hours
                )

            st.success("Your learning roadmap is ready!")
            col1, col2 = st.columns(2)
            col1.metric("Total Duration", f"{total_days} days")
            col2.metric("Available Study Time", f"{total_hours:g} hours")

            st.markdown("---")
            st.subheader(f"Your {skill.strip()} Learning Roadmap")
            st.markdown(roadmap)

            st.download_button(
                "Download Roadmap",
                data=roadmap,
                file_name="my_learning_roadmap.md",
                mime="text/markdown",
                use_container_width=True
            )

        except ValueError as error:
            st.warning(str(error))
        except Exception as error:
            st.error(f"Something went wrong while generating the roadmap: {error}")


st.markdown("---")
st.caption("AI Learning Roadmap Generator | Powered by Streamlit and Groq")
