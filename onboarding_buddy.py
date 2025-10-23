"""
Onboarding Buddy - AI-Powered Q&A Assistant
Answers new hire questions using company knowledge base and context.
"""
from typing import List, Dict, Any, Optional
import os
from anthropic import Anthropic


class OnboardingBuddy:
    """AI assistant that helps new hires with onboarding questions."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize onboarding buddy.

        Args:
            api_key: Anthropic API key (optional, uses env var if not provided)
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY must be set")

        self.client = Anthropic(api_key=self.api_key)
        self.model = "claude-sonnet-4-20250514"
        self.conversation_history = []

    def answer_question(
        self,
        question: str,
        role: str = "Software Engineer",
        tech_stack: List[str] = None,
        company_context: str = ""
    ) -> Dict[str, Any]:
        """
        Answer a new hire's onboarding question.

        Args:
            question: The question from the new hire
            role: Job role/title
            tech_stack: List of technologies they'll be working with
            company_context: Additional company-specific context

        Returns:
            Dictionary containing answer and suggested follow-ups
        """
        tech_stack = tech_stack or []

        # Build context-aware system prompt
        system_prompt = self._build_system_prompt(role, tech_stack, company_context)

        # Add question to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": question
        })

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                system=system_prompt,
                messages=self.conversation_history
            )

            answer = response.content[0].text

            # Add response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": answer
            })

            # Generate follow-up suggestions
            follow_ups = self._generate_follow_ups(question, answer, role)

            return {
                'success': True,
                'question': question,
                'answer': answer,
                'follow_up_questions': follow_ups,
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'answer': 'Unable to answer question at this time.',
                'follow_up_questions': [],
            }

    def _build_system_prompt(
        self,
        role: str,
        tech_stack: List[str],
        company_context: str
    ) -> str:
        """Build context-aware system prompt."""
        tech_list = ", ".join(tech_stack) if tech_stack else "various technologies"

        prompt = f"""You are an experienced onboarding buddy helping a new {role} get up to speed.

Your role:
- Answer questions clearly and concisely
- Provide practical, actionable advice
- Share best practices and common pitfalls
- Be encouraging and supportive
- Point to relevant resources when available

New hire's role: {role}
Tech stack: {tech_list}
"""

        if company_context:
            prompt += f"\nCompany context:\n{company_context}\n"

        prompt += """
Important:
- If you don't know something specific to this company, say so and suggest who to ask
- Focus on being helpful rather than comprehensive
- Use examples when explaining concepts
- Keep answers practical and relevant to their role
"""

        return prompt

    def _generate_follow_ups(
        self,
        question: str,
        answer: str,
        role: str
    ) -> List[str]:
        """Generate suggested follow-up questions."""
        # Simple follow-up suggestions based on common patterns
        follow_ups = []

        # Topic-based suggestions
        if any(keyword in question.lower() for keyword in ['setup', 'install', 'configure']):
            follow_ups.append("What are common issues during setup?")
            follow_ups.append("How do I verify my setup is correct?")

        if any(keyword in question.lower() for keyword in ['deploy', 'release', 'production']):
            follow_ups.append("What's the rollback process if something goes wrong?")
            follow_ups.append("Who do I notify before deploying?")

        if any(keyword in question.lower() for keyword in ['code review', 'pr', 'pull request']):
            follow_ups.append("How long should I wait for review feedback?")
            follow_ups.append("What makes a good PR description?")

        if any(keyword in question.lower() for keyword in ['test', 'testing']):
            follow_ups.append("What's the minimum test coverage required?")
            follow_ups.append("How do I run tests locally?")

        # Role-specific suggestions
        if not follow_ups:
            if "engineer" in role.lower():
                follow_ups = [
                    "What's the development workflow?",
                    "Where is the team documentation?",
                    "Who should I ask for code reviews?"
                ]

        return follow_ups[:3]  # Return top 3

    def reset_conversation(self):
        """Reset conversation history."""
        self.conversation_history = []

    def get_common_questions(self, role: str = "Software Engineer") -> List[Dict[str, str]]:
        """
        Get common onboarding questions for a role.

        Args:
            role: Job role/title

        Returns:
            List of common questions with categories
        """
        common = [
            {
                'category': 'Getting Started',
                'questions': [
                    "How do I set up my development environment?",
                    "Where can I find the team documentation?",
                    "What's the first task I should work on?",
                    "Who are the key people I should meet?"
                ]
            },
            {
                'category': 'Development Process',
                'questions': [
                    "What's the git workflow for the team?",
                    "How do I create and submit a pull request?",
                    "What's the code review process?",
                    "How often do we deploy to production?"
                ]
            },
            {
                'category': 'Tools & Systems',
                'questions': [
                    "What project management tool do we use?",
                    "How do I access staging and production environments?",
                    "Where are the CI/CD pipelines?",
                    "What monitoring tools should I know?"
                ]
            },
            {
                'category': 'Team & Culture',
                'questions': [
                    "What are the team's working hours?",
                    "How do daily standups work?",
                    "What's the on-call rotation process?",
                    "How do we handle urgent bugs?"
                ]
            }
        ]

        return common
