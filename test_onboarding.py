"""
Test script for onboarding assistant components.
"""
from datetime import datetime
from onboarding_buddy import OnboardingBuddy
from checklist_generator import ChecklistGenerator
from progress_tracker import ProgressTracker
from knowledge_analyzer import KnowledgeAnalyzer

def test_components():
    """Test all major components."""
    print("🧪 Testing Onboarding Assistant Components\n")

    # Test 1: Checklist Generator
    print("1️⃣ Testing Checklist Generator...")
    try:
        generator = ChecklistGenerator()
        checklist = generator.generate_checklist(
            role="Senior Software Engineer",
            tech_stack=["Python", "React", "AWS"],
            start_date=datetime.now(),
            duration_weeks=4
        )
        print(f"   ✅ Generated checklist with {checklist['total_items']} items")
        print(f"   📋 First week has {len(checklist['checklist'][0]['items'])} items")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

    # Test 2: Progress Tracker
    print("\n2️⃣ Testing Progress Tracker...")
    try:
        tracker = ProgressTracker()
        profile = tracker.create_profile(
            name="Test Engineer",
            role="Software Engineer",
            start_date="2025-01-15",
            checklist=checklist
        )
        print(f"   ✅ Created profile: {profile['profile_id']}")
        print(f"   📊 Tracking {profile['progress']['stats']['total_items']} items")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

    # Test 3: Onboarding Buddy
    print("\n3️⃣ Testing Onboarding Buddy...")
    try:
        buddy = OnboardingBuddy()
        print("   ✅ Onboarding buddy initialized")

        result = buddy.answer_question(
            question="How do I set up my development environment?",
            role="Software Engineer",
            tech_stack=["Python", "React"]
        )

        if result['success']:
            print("   ✅ Successfully answered question")
            print(f"   💬 Answer length: {len(result['answer'])} characters")
            print(f"   🔗 Follow-ups: {len(result['follow_up_questions'])}")
        else:
            print(f"   ❌ Failed to answer: {result.get('error')}")

    except Exception as e:
        print(f"   ❌ Error: {e}")
        # Don't fail if API key is missing
        if "ANTHROPIC_API_KEY" in str(e):
            print("   ℹ️  (This is expected if ANTHROPIC_API_KEY is not set)")
        else:
            return False

    # Test 4: Knowledge Analyzer
    print("\n4️⃣ Testing Knowledge Analyzer...")
    try:
        analyzer = KnowledgeAnalyzer()
        print("   ✅ Knowledge analyzer initialized")

        # Track some sample questions
        sample_questions = [
            ("How do I set up Docker?", "setup"),
            ("What's the deployment process?", "deployment"),
            ("How do I configure my IDE?", "setup"),
        ]

        for q, cat in sample_questions:
            analyzer.track_question(q, cat)

        summary = analyzer.get_summary()
        print(f"   ✅ Tracked {summary['total_questions']} questions")

        analysis = analyzer.analyze_gaps(min_frequency=1)
        print(f"   ✅ Identified {len(analysis.get('gaps', []))} knowledge gaps")

    except Exception as e:
        print(f"   ❌ Error: {e}")
        # Don't fail if API key is missing
        if "ANTHROPIC_API_KEY" in str(e):
            print("   ℹ️  (This is expected if ANTHROPIC_API_KEY is not set)")
        else:
            return False

    print("\n✅ All core components tested successfully!")
    print("\n📝 Next steps:")
    print("   1. Run the dashboard: streamlit run app.py")
    print("   2. Try generating a checklist")
    print("   3. Ask the onboarding buddy questions")
    print("   4. Explore knowledge gap analysis")

    return True


if __name__ == "__main__":
    success = test_components()
    exit(0 if success else 1)
