"""
Onboarding Assistant - Streamlit Dashboard
AI-powered onboarding automation system for engineering teams.
"""
import streamlit as st
from datetime import datetime
import plotly.graph_objects as go
from dotenv import load_dotenv

from onboarding_buddy import OnboardingBuddy
from checklist_generator import ChecklistGenerator
from progress_tracker import ProgressTracker
from knowledge_analyzer import KnowledgeAnalyzer

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Onboarding Assistant",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stAlert {
        margin-top: 1rem;
    }
    .checklist-item {
        padding: 10px;
        margin: 5px 0;
        border-left: 3px solid #1f77b4;
        background-color: #f0f2f6;
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Main application function."""
    st.title("🚀 Engineering Onboarding Assistant")
    st.markdown("**AI-Powered Onboarding Automation for Engineering Teams**")

    # Sidebar navigation
    with st.sidebar:
        st.header("Navigation")
        page = st.radio(
            "Select Page",
            ["🏠 Home", "✅ Create Checklist", "💬 Ask Questions", "📊 Track Progress", "📚 Knowledge Gaps"]
        )

        st.divider()
        st.caption("Built with Claude AI")

    # Route to appropriate page
    if page == "🏠 Home":
        show_home()
    elif page == "✅ Create Checklist":
        show_checklist_generator()
    elif page == "💬 Ask Questions":
        show_onboarding_buddy()
    elif page == "📊 Track Progress":
        show_progress_tracker()
    elif page == "📚 Knowledge Gaps":
        show_knowledge_analyzer()


def show_home():
    """Show home page."""
    st.markdown("### Welcome to the Onboarding Assistant!")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        #### What This Tool Does:

        **✅ Personalized Checklists**
        - Auto-generated based on role and tech stack
        - Organized by week with time estimates
        - Priority-based ordering

        **💬 AI Onboarding Buddy**
        - Answers common new hire questions
        - Context-aware responses
        - Suggests follow-up questions

        **📊 Progress Tracking**
        - Track completion of onboarding items
        - Visual progress charts
        - Identify if new hires are on track
        """)

    with col2:
        st.markdown("""
        #### Key Features:

        **📚 Knowledge Gap Analysis**
        - Identifies frequently asked questions
        - Suggests documentation improvements
        - Generates doc outlines automatically

        **🎯 Benefits:**
        - Faster ramp-up time
        - Consistent onboarding experience
        - Data-driven doc improvements
        - Reduced manager overhead
        """)

    st.divider()

    st.markdown("### Quick Start")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("**Step 1: Create Checklist**\n\nGenerate a personalized onboarding checklist for a new hire")

    with col2:
        st.info("**Step 2: Ask Questions**\n\nUse the AI buddy to answer onboarding questions")

    with col3:
        st.info("**Step 3: Track Progress**\n\nMonitor completion and identify bottlenecks")


def show_checklist_generator():
    """Show checklist generator page."""
    st.markdown("## ✅ Generate Onboarding Checklist")

    col1, col2 = st.columns(2)

    with col1:
        role = st.text_input(
            "Job Role",
            value="Senior Software Engineer",
            help="Enter the job title (e.g., Software Engineer, Engineering Manager)"
        )

        start_date = st.date_input(
            "Start Date",
            value=datetime.now(),
            help="New hire's start date"
        )

    with col2:
        tech_stack_input = st.text_input(
            "Tech Stack (comma-separated)",
            value="Python, React, AWS, Docker",
            help="Technologies the new hire will work with"
        )

        duration_weeks = st.slider(
            "Onboarding Duration (weeks)",
            min_value=2,
            max_value=8,
            value=4,
            help="Length of onboarding period"
        )

    if st.button("Generate Checklist", type="primary"):
        tech_stack = [tech.strip() for tech in tech_stack_input.split(',')]

        with st.spinner("Generating personalized checklist..."):
            generator = ChecklistGenerator()
            checklist = generator.generate_checklist(
                role=role,
                tech_stack=tech_stack,
                start_date=datetime.combine(start_date, datetime.min.time()),
                duration_weeks=duration_weeks
            )

            st.session_state['generated_checklist'] = checklist

    # Display checklist if generated
    if 'generated_checklist' in st.session_state:
        checklist = st.session_state['generated_checklist']

        st.success(f"✅ Generated {checklist['total_items']} checklist items")

        # Summary
        st.markdown("### Summary")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Items", checklist['total_items'])
        with col2:
            st.metric("Duration", f"{checklist['duration_weeks']} weeks")
        with col3:
            st.metric("Tech Stack", len(checklist['tech_stack']))

        # Checklist by week
        st.markdown("### Checklist by Week")

        for week_data in checklist['checklist']:
            with st.expander(
                f"📅 Week {week_data['week']} ({week_data['start_date']} to {week_data['end_date']}) - "
                f"{len(week_data['items'])} items, ~{week_data['estimated_hours']:.1f} hours",
                expanded=week_data['week'] == 1
            ):
                for idx, item in enumerate(week_data['items'], 1):
                    priority_emoji = {
                        'high': '🔴',
                        'medium': '🟡',
                        'low': '🟢'
                    }.get(item['priority'], '⚪')

                    st.markdown(f"""
                    **{idx}. {item['title']}** {priority_emoji}
                    - Category: {item['category']}
                    - Estimated time: {item['estimated_time']}
                    """)


def show_onboarding_buddy():
    """Show onboarding buddy (Q&A) page."""
    st.markdown("## 💬 Ask Your Onboarding Buddy")

    # Initialize session state
    if 'buddy' not in st.session_state:
        try:
            st.session_state['buddy'] = OnboardingBuddy()
        except ValueError as e:
            st.error(f"⚠️ {e}")
            st.info("Please set your ANTHROPIC_API_KEY in the .env file")
            return

    if 'conversation' not in st.session_state:
        st.session_state['conversation'] = []

    # Configuration
    with st.expander("⚙️ Configure Context", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            role = st.text_input("Your Role", value="Software Engineer")
        with col2:
            tech_stack = st.text_input("Tech Stack", value="Python, React")

    # Common questions
    st.markdown("### Common Questions")
    common_qs = st.session_state['buddy'].get_common_questions(role)

    for category in common_qs:
        with st.expander(f"📁 {category['category']}"):
            for q in category['questions']:
                if st.button(q, key=f"common_{q}"):
                    st.session_state['current_question'] = q

    # Question input
    st.markdown("### Ask a Question")
    question = st.text_area(
        "Your question:",
        value=st.session_state.get('current_question', ''),
        height=100,
        key="question_input"
    )

    if st.button("Get Answer", type="primary"):
        if question:
            with st.spinner("Thinking..."):
                tech_list = [t.strip() for t in tech_stack.split(',')]
                result = st.session_state['buddy'].answer_question(
                    question=question,
                    role=role,
                    tech_stack=tech_list
                )

                if result['success']:
                    st.session_state['conversation'].append(result)

    # Display conversation
    if st.session_state['conversation']:
        st.markdown("### Conversation History")
        for i, qa in enumerate(reversed(st.session_state['conversation'])):
            with st.container():
                st.markdown(f"**Q: {qa['question']}**")
                st.markdown(qa['answer'])

                if qa.get('follow_up_questions'):
                    st.markdown("*Suggested follow-ups:*")
                    for fq in qa['follow_up_questions']:
                        if st.button(f"↪️ {fq}", key=f"followup_{i}_{fq}"):
                            st.session_state['current_question'] = fq
                            st.rerun()

                st.divider()


def show_progress_tracker():
    """Show progress tracking page."""
    st.markdown("## 📊 Track Onboarding Progress")

    tracker = ProgressTracker()

    # List existing profiles
    profiles = tracker.list_profiles()

    if profiles:
        st.markdown("### Existing Profiles")

        profile_names = [f"{p['name']} ({p['role']}) - {p['completion']:.1f}% complete" for p in profiles]
        selected_idx = st.selectbox("Select Profile", range(len(profiles)), format_func=lambda x: profile_names[x])

        if selected_idx is not None:
            selected_profile = profiles[selected_idx]
            progress = tracker.get_progress(selected_profile['profile_id'])

            # Display stats
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Completion", f"{progress['stats']['completion_percentage']:.1f}%")
            with col2:
                st.metric("Completed Items", f"{progress['stats']['completed_items']}/{progress['stats']['total_items']}")
            with col3:
                st.metric("Current Week", progress['current_week'])
            with col4:
                status = "✅ On Track" if progress['stats']['on_track'] else "⚠️ Behind"
                st.metric("Status", status)

            # Progress chart
            st.markdown("### Progress by Week")

            weeks = [w['week'] for w in progress['completion_by_week']]
            completion_pct = [w['completion_percentage'] for w in progress['completion_by_week']]

            fig = go.Figure(data=[
                go.Bar(x=weeks, y=completion_pct, marker_color='#1f77b4')
            ])
            fig.update_layout(
                title="Completion by Week",
                xaxis_title="Week",
                yaxis_title="Completion %",
                yaxis_range=[0, 100]
            )
            st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No profiles yet. Create a checklist first, then track progress here.")


def show_knowledge_analyzer():
    """Show knowledge gap analysis page."""
    st.markdown("## 📚 Knowledge Gap Analysis")

    # Initialize analyzer
    if 'analyzer' not in st.session_state:
        try:
            st.session_state['analyzer'] = KnowledgeAnalyzer()
        except ValueError as e:
            st.error(f"⚠️ {e}")
            return

    analyzer = st.session_state['analyzer']

    # Add sample questions for demo
    if st.button("Add Sample Questions (Demo)"):
        sample_questions = [
            ("How do I set up my development environment?", "setup"),
            ("What's the deployment process?", "deployment"),
            ("How do I set up Docker locally?", "setup"),
            ("Where do I find staging credentials?", "access"),
            ("How do code reviews work?", "code_review"),
            ("What's the git workflow?", "process"),
        ]

        for q, cat in sample_questions:
            analyzer.track_question(q, cat)

        st.success("Added sample questions!")

    # Analyze gaps
    if st.button("Analyze Knowledge Gaps", type="primary"):
        analysis = analyzer.analyze_gaps(min_frequency=1)  # Lower threshold for demo

        if analysis.get('gaps'):
            st.markdown("### Identified Knowledge Gaps")

            for gap in analysis['gaps']:
                with st.expander(f"📌 {gap['theme'].title()} ({gap['frequency']} questions)"):
                    st.markdown("**Questions:**")
                    for q in gap['questions']:
                        st.markdown(f"- {q}")

            st.markdown("### Recommendations")

            for rec in analysis['recommendations']:
                priority_color = {
                    'high': '🔴',
                    'medium': '🟡',
                    'low': '🟢'
                }.get(rec['priority'], '⚪')

                st.markdown(f"""
                **{rec['title']}** {priority_color}

                {rec['description']}

                *Asked {rec['frequency']} times*
                """)
        else:
            st.info(analysis.get('message', 'No gaps identified yet'))


if __name__ == "__main__":
    main()
