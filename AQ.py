import streamlit as st
import json

# Configure page settings
st.set_page_config(
    page_title="AQ - Adaptability Quotient Assessment",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS to apply dark backgrounds, subtle glowing elements, and premium typography
custom_css = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* Global Dark Slate overrides matching image_4e4f47.png */
    .stApp {
        background-color: #090d16 !important;
        color: #f1f5f9 !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* Modern Glassmorphic Container Card Styling */
    .main-card {
        background-color: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 20px;
        padding: 2.25rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.4), 0 8px 10px -6px rgba(0, 0, 0, 0.4);
    }

    /* Text & Gradient Heading Layouts */
    .title-gradient {
        background: linear-gradient(135deg, #38bdf8 0%, #818cf8 50%, #a78bfa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.75rem;
        text-align: center;
        margin-bottom: 0.5rem;
        letter-spacing: -0.03em;
    }

    .subtitle-slate {
        text-align: center;
        color: #94a3b8;
        font-size: 1.15rem;
        font-weight: 500;
        margin-bottom: 2rem;
    }

    /* Subsections matching visual margins */
    h1, h2, h3, h4, p {
        color: #f1f5f9 !important;
    }

    /* Action styling for buttons */
    div.stButton > button {
        border-radius: 14px;
        padding: 0.7rem 2.2rem;
        font-weight: 600;
        background: linear-gradient(135deg, #3b82f6 0%, #4f46e5 100%) !important;
        color: #ffffff !important;
        border: none !important;
        transition: all 0.2s ease-in-out;
    }

    div.stButton > button:hover:not(:disabled) {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4);
    }

    /* Disable style when selection hasn't been made yet */
    div.stButton > button:disabled {
        background: #1e293b !important;
        color: #64748b !important;
        cursor: not-allowed;
        transform: none !important;
        box-shadow: none !important;
    }

    /* Override standard Streamlit widgets to match dark backgrounds */
    div.row-widget.stRadio > div {
        background-color: #0b1329 !important;
        padding: 16px !important;
        border-radius: 14px !important;
        border: 1px solid #1e293b !important;
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

if 'step' not in st.session_state:
    st.session_state.step = 'intro'  # Steps: 'intro', 'test', 'results'
if 'current_q_idx' not in st.session_state:
    st.session_state.current_q_idx = 0
if 'answers' not in st.session_state:
    st.session_state.answers = {}

# Full question dataset updated with your specified options, scores, and interpretations
AQ_QUESTIONS = [
    {
        "id": 1,
        "dimension": "Social Adaptability",
        "question": "Imagine you arrive at a workshop where participants have already formed groups. You don't know anyone, and you need to join one of the groups.",
        "options": {
            "A": "Wait until someone invites me into a group.",
            "B": "Join a group and mostly listen at first.",
            "C": "Introduce myself and join the discussion when comfortable.",
            "D": "Introduce myself and actively look for ways to contribute."
        },
        "scores": {
            "A": 1, "B": 2, "C": 3, "D": 4
        },
        "interpretations": {
            "A": "Prefers familiar situations and waits for others to take the lead.",
            "B": "Comfortable entering new situations but takes time to engage.",
            "C": "Adapts to unfamiliar groups after observing and understanding the environment.",
            "D": "Quickly integrates into unfamiliar situations and actively contributes."
        }
    },
    {
        "id": 2,
        "dimension": "Unlearning Ability",
        "question": "You have always used a mouse to work in Excel and can complete tasks very quickly. However, new research suggests keyboard shortcuts can significantly improve productivity.",
        "options": {
            "A": "Continue using the mouse because it already works well for me.",
            "B": "Compare both methods and use whichever helps me work better.",
            "C": "Learn a few shortcuts for tasks I do often.",
            "D": "Wait until keyboard shortcuts become more common before changing."
        },
        "scores": {
            "A": 1, "B": 4, "C": 3, "D": 2
        },
        "interpretations": {
            "A": "Relies heavily on existing habits and past success.",
            "B": "Evaluates evidence objectively and adopts the most effective approach.",
            "C": "Open to experimenting with new methods.",
            "D": "Prefers social proof before changing behavior."
        }
    },
    {
        "id": 3,
        "dimension": "Information Adaptability",
        "question": "You travel to work using the same route every day. One morning, a navigation app suggests a different route that may save time.",
        "options": {
            "A": "Continue using my usual route because I know it well.",
            "B": "Keep the suggestion in mind but stay with my normal route.",
            "C": "Try the new route and compare it with my usual one.",
            "D": "Follow the app's suggestion without much thought."
        },
        "scores": {
            "A": 1, "B": 2, "C": 4, "D": 3
        },
        "interpretations": {
            "A": "Trusts familiarity over new information.",
            "B": "Notices new information but rarely acts on it.",
            "C": "Tests new information before deciding what works best.",
            "D": "Open to change, though without independent evaluation."
        }
    },
    {
        "id": 4,
        "dimension": "Adaptive Problem Solving",
        "question": "You're solving a puzzle. After 20 minutes, your approach isn't working.",
        "options": {
            "A": "Step back and try a different way of solving it.",
            "B": "Keep working with the same approach for a bit longer.",
            "C": "Take a break and return with a fresh mind.",
            "D": "Look for a hint to point me in the right direction."
        },
        "scores": {
            "A": 4, "B": 1, "C": 2, "D": 3
        },
        "interpretations": {
            "A": "Willing to change strategy when current methods aren't working.",
            "B": "Continues with an ineffective approach despite evidence.",
            "C": "Creates space for reflection but doesn't immediately adapt.",
            "D": "Seeks new information to improve the current strategy."
        }
    },
    {
        "id": 5,
        "dimension": "Decision Adaptability",
        "question": "You join a long queue because it appears to be moving normally. A few minutes later, you notice another queue moving much faster.",
        "options": {
            "A": "Stay in my queue because I've already waited this long.",
            "B": "Watch both queues for a while before deciding.",
            "C": "Ask someone why the other queue is moving faster.",
            "D": "Switch queues if it consistently seems like the better option."
        },
        "scores": {
            "A": 1, "B": 2, "C": 3, "D": 4
        },
        "interpretations": {
            "A": "Allows past investment to influence future decisions.",
            "B": "Recognizes alternatives but hesitates to act.",
            "C": "Seeks additional information before changing direction.",
            "D": "Updates decisions based on current evidence rather than past effort."
        }
    },
    {
        "id": 6,
        "dimension": "Career Adaptability",
        "question": "You start an internship expecting to enjoy one type of work. After a few weeks, you realize that another type of work interests you more and seems to suit your strengths.",
        "options": {
            "A": "Continue focusing on the path I originally planned.",
            "B": "Explore whether this new area is a better fit for me.",
            "C": "Give it more time before reconsidering my plans.",
            "D": "Learn more about the new area while keeping my original plan in mind."
        },
        "scores": {
            "A": 1, "B": 4, "C": 2, "D": 3
        },
        "interpretations": {
            "A": "Treats career plans as fixed and difficult to change.",
            "B": "Reassesses assumptions and adjusts direction based on experience.",
            "C": "Acknowledges new information but delays action.",
            "D": "Explores alternatives while maintaining flexibility."
        }
    }
]


def render_score_meter(percentage, category_title, color_hex):
    """Generates a premium, dynamic SVG semi-circular gauge inside Streamlit results frame."""
    gauge_html = f"""
    <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; font-family: 'Inter', sans-serif; margin-bottom: 25px;">
        <svg width="240" height="140" viewBox="0 0 200 120">
            <!-- Dark Mode Arc Track -->
            <path d="M20 100 A 80 80 0 0 1 180 100" fill="none" stroke="#1e293b" stroke-width="16" stroke-linecap="round"/>

            <!-- Colored Progress Arc -->
            <path id="score-arc" d="M20 100 A 80 80 0 0 1 180 100" fill="none" stroke="{color_hex}" stroke-width="16" stroke-linecap="round"
                stroke-dasharray="251" stroke-dashoffset="{251 - (251 * percentage / 100)}"
                style="transition: stroke-dashoffset 1.5s ease-out;" />

            <!-- Text Center Metrics -->
            <text x="100" y="75" text-anchor="middle" font-size="28" font-weight="800" fill="#f8fafc">{percentage}%</text>
            <text x="100" y="98" text-anchor="middle" font-size="9" font-weight="700" fill="#94a3b8" letter-spacing="1">ADAPTABILITY INDEX</text>
        </svg>
        <div style="background-color: {color_hex}20; border: 1px solid {color_hex}50; border-radius: 9999px; padding: 6px 20px; color: {color_hex}; font-weight: 700; font-size: 1.1rem; text-align: center; margin-top: -10px;">
            {category_title}
        </div>
    </div>
    """
    return st.components.v1.html(gauge_html, height=185)


# SECTION 1: WELCOME SCREEN (Matches exactly image_4e4f47.png copy with custom callout highlights)
if st.session_state.step == 'intro':
    st.markdown("<h1 class='title-gradient'>Adaptability Quotient (AQ) Test</h1>", unsafe_allow_html=True)
    st.write("---")

    # Layout structure updated with user specified Why AQ Matters text
    st.markdown("""
    ### Why AQ Matters
    For years, we have focused on IQ—how intelligent we are. Later, we realized EQ matters too—how well we understand and work with people. But in today's rapidly changing world, there is another quotient that is becoming equally important: AQ, or Adaptability Quotient. AQ is our ability to adjust when circumstances change, learn new skills, unlearn outdated beliefs, and move forward when plans don't go as expected. Because life doesn't always reward the strongest or even the smartest—it often rewards those who can adapt, grow, and keep moving when the rules change.
    """)

    st.markdown("""
    <div class="main-card" style="margin-top: 1.5rem;">
        <h4 style="margin-top:0; margin-bottom: 12px; font-weight:700; color:#38bdf8;">📋 About the Test:</h4>
        <ul style="margin-bottom:0; padding-left:20px; line-height: 1.6; color:#cbd5e1;">
            <li style="margin-bottom: 8px;">There are <b>6 situational and mindset-based questions</b> designed to evaluate critical domains of responsiveness.</li>
            <li style="margin-bottom: 8px;">Take less time to answer—go with what comes immediately to your mind.</li>
        </ul>
    </div>

    <div class="main-card" style="border: 1px solid #1e293b; border-left: 4px solid #f59e0b; background-color: #0b1329; margin-top: 1rem; padding: 1.5rem; box-shadow: 0 4px 20px rgba(245, 158, 11, 0.05);">
        <p style="margin: 0; line-height: 1.6; color: #cbd5e1; font-size: 1rem;">
            <span style="color: #f59e0b; font-weight: 700; font-size: 1.05rem;">💡 Honesty is key:</span> There are no 'right' or 'wrong' answers. Select the choice that represents your natural, true response behavior in real situations.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    if st.button("🚀 Take Your Test", use_container_width=True):
        st.session_state.step = 'test'
        st.session_state.current_q_idx = 0
        st.session_state.answers = {}
        st.rerun()


# SECTION 2: ASSESSMENT INTERACTIVE WIZARD
elif st.session_state.step == 'test':
    total_questions = len(AQ_QUESTIONS)
    current_idx = st.session_state.current_q_idx
    current_question = AQ_QUESTIONS[current_idx]

    # Progress visual bar rendering
    progress_val = float(current_idx) / total_questions
    st.progress(progress_val)
    st.markdown(
        f"<p style='text-align: right; color: #94a3b8; font-size: 0.9rem; margin-top: -10px;'>Question {current_idx + 1} of {total_questions}</p>",
        unsafe_allow_html=True)

    # Dynamic scenario card representation (Dimension Badge removed entirely as requested)
    st.markdown(f"""
    <div class="main-card">
        <h3 style="margin-top: 5px; font-weight: 700; line-height: 1.45; color: #f8fafc;">{current_question['question']}</h3>
    </div>
    """, unsafe_allow_html=True)

    # Configure multiple-choice list
    options_keys = list(current_question['options'].keys())
    options_labels = [f"{k}. {v}" for k, v in current_question['options'].items()]

    previous_choice = st.session_state.answers.get(current_question['id'], None)

    # Force default selection to None so that 4 options are completely deselected initially
    if previous_choice in options_keys:
        default_index = options_keys.index(previous_choice)
    else:
        default_index = None

    selected_label_display = st.radio(
        label="Select your natural behavioral response choice:",
        options=options_labels,
        index=default_index,
        key=f"q_{current_question['id']}"
    )

    # Capture raw single-character choice key ('A', 'B', 'C' or 'D')
    if selected_label_display:
        selected_char = selected_label_display[0]
        st.session_state.answers[current_question['id']] = selected_char

    # Action navigation buttons
    st.write("---")
    col1, col2 = st.columns([1, 1])

    with col1:
        if current_idx > 0:
            if st.button("⬅️ Previous", use_container_width=True):
                st.session_state.current_q_idx -= 1
                st.rerun()
        else:
            st.button("⬅️ Previous", disabled=True, use_container_width=True)

    # Check if a choice has been selected to enable navigation to the next stage
    has_selection = current_question['id'] in st.session_state.answers

    with col2:
        if current_idx < total_questions - 1:
            if st.button("Next Question ➡️", use_container_width=True, disabled=not has_selection):
                st.session_state.current_q_idx += 1
                st.rerun()
        else:
            if st.button("📊 Calculate AQ Profile", use_container_width=True, disabled=not has_selection):
                st.session_state.step = 'results'
                st.rerun()


# SECTION 3: ASSESSMENT RESULTS REPORT
elif st.session_state.step == 'results':
    st.markdown("<h1 class='title-gradient'>Your Adaptability Profile</h1>", unsafe_allow_html=True)
    st.write("---")

    # Score calculation algorithm with dynamic option scores
    total_score = 0
    dimension_scores = {}

    for q in AQ_QUESTIONS:
        selected_key = st.session_state.answers.get(q['id'], "A")
        # Extract score dynamically from question's own custom dictionary
        points = q['scores'].get(selected_key, 1)
        total_score += points
        dimension_scores[q['dimension']] = points

    # Formula conversion: AQ% = (Total / 24) * 100 (supports 1 decimal point for metrics like 87.5%)
    aq_percentage_raw = (total_score / 24) * 100
    aq_percentage = round(aq_percentage_raw, 1)
    if aq_percentage.is_integer():
        aq_percentage = int(aq_percentage)

    # Profile Categorization Rules aligning with exact specifications
    if aq_percentage >= 85:
        category = "ADAPTABILITY CHAMPION"
        color_hex = "#10b981"  # Emerald
        category_desc = "You adapt quickly to new information, changing circumstances, and unfamiliar situations. You are comfortable revising assumptions and adjusting your approach when evidence suggests a better path."
    elif aq_percentage >= 70:
        category = "ADAPTIVE THINKER"
        color_hex = "#3b82f6"  # Blue
        category_desc = "You generally respond well to change and are willing to explore new approaches. You balance flexibility with thoughtful decision-making."
    elif aq_percentage >= 55:
        category = "SITUATIONAL ADAPTER"
        color_hex = "#f59e0b"  # Amber
        category_desc = "You adapt when necessary but often prefer familiar routines and proven methods. You are open to change when the benefits are clear."
    elif aq_percentage >= 40:
        category = "STABILITY SEEKER"
        color_hex = "#f97316"  # Orange
        category_desc = "You value consistency and predictability. While dependable, you may hold on to existing approaches longer than needed when circumstances change."
    else:
        category = "COMFORT ZONE DEFENDER"
        color_hex = "#ef4444"  # Red
        category_desc = "You strongly prefer familiar methods, environments, and plans. Sudden change can feel disruptive, and you may resist altering assumptions even when new information becomes available."

    # Gauge visual rendering
    render_score_meter(aq_percentage, category, color_hex)

    # Highlight Summary Layout
    st.markdown(f"""
    <div style="background-color: #0f172a; border-left: 5px solid {color_hex}; border-radius: 12px; padding: 1.5rem; margin-bottom: 2rem;">
        <h4 style="margin: 0 0 8px 0; color: #f8fafc; font-weight: 700;">Score Breakdown: {total_score} / 24 Points</h4>
        <p style="margin: 0; color: #cbd5e1; line-height: 1.6; font-size: 0.95rem;">{category_desc}</p>
    </div>
    """, unsafe_allow_html=True)

    # Render high-performance interactive Radar Chart via embedded Chart.js
    st.markdown("### 📊 Dimensions Analysis")

    radar_labels = list(dimension_scores.keys())
    radar_values = list(dimension_scores.values())

    chart_labels_json = json.dumps(radar_labels)
    chart_values_json = json.dumps(radar_values)

    chart_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            body {{
                background-color: #090d16;
                margin: 0;
                padding: 10px;
                display: flex;
                justify-content: center;
                align-items: center;
            }}
            .container {{
                width: 90%;
                max-width: 400px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <canvas id="radarCanvas"></canvas>
        </div>
        <script>
            const ctx = document.getElementById('radarCanvas').getContext('2d');
            new Chart(ctx, {{
                type: 'radar',
                data: {{
                    labels: {chart_labels_json},
                    datasets: [{{
                        label: 'Dimension Metric (Max: 4)',
                        data: {chart_values_json},
                        fill: true,
                        backgroundColor: 'rgba(99, 102, 241, 0.2)',
                        borderColor: '#818cf8',
                        pointBackgroundColor: '#38bdf8',
                        pointBorderColor: '#ffffff',
                        borderWidth: 2.5
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: true,
                    scales: {{
                        r: {{
                            angleLines: {{ color: '#1e293b' }},
                            grid: {{ color: '#1e293b' }},
                            pointLabels: {{
                                font: {{ size: 10, family: 'Inter', weight: 'bold' }},
                                color: '#94a3b8'
                            }},
                            ticks: {{
                                stepSize: 1,
                                showLabelBackdrop: false,
                                font: {{ size: 8 }},
                                color: '#475569'
                            }},
                            min: 0,
                            max: 4
                        }}
                    }},
                    plugins: {{
                        legend: {{ display: false }}
                    }}
                }}
            }});
        </script>
    </body>
    </html>
    """
    st.components.v1.html(chart_html, height=360)

    # Display individual answer selections & precise diagnostic interpretations
    st.markdown("### 📋 Detailed Diagnostic Breakdown")
    st.write("Review the specific actions selected for each test scenario and their diagnostic definitions:")

    for idx, q_data in enumerate(AQ_QUESTIONS):
        chosen_key = st.session_state.answers.get(q_data['id'], "A")
        chosen_text = q_data['options'][chosen_key]
        interpretation = q_data['interpretations'][chosen_key]
        points_earned = q_data['scores'].get(chosen_key, 1)

        # Indicator bullet color based on selected point scale
        bullet = "🟢" if points_earned == 4 else "🔵" if points_earned == 3 else "🟡" if points_earned == 2 else "🟠"

        with st.expander(f"{bullet} Scenario {idx + 1}: {q_data['dimension']} (Score: {points_earned}/4)"):
            st.markdown(f"**Context Situation:**  \n*{q_data['question']}*")
            st.markdown(f"**Selected Action:**  \n`Choice {chosen_key}: {chosen_text}`")
            st.markdown(
                f"**Behavioral Diagnostic:**  \n👉 <span style='color:#38bdf8; font-weight:600;'>{interpretation}</span>",
                unsafe_allow_html=True)

    # Restructuring button to clear progress state
    st.write("---")
    st.write("Would you like to measure your mindset parameters again or share this assessment?")
    if st.button("🔄 Retake AQ Test", use_container_width=True):
        st.session_state.step = 'intro'
        st.session_state.current_q_idx = 0
        st.session_state.answers = {}
        st.rerun()