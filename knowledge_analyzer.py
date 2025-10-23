"""
Knowledge Gap Analyzer
Identifies gaps in onboarding documentation and suggests improvements.
"""
from typing import List, Dict, Any, Optional
from collections import Counter
import os
from anthropic import Anthropic


class KnowledgeAnalyzer:
    """Analyzes common questions to identify documentation gaps."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize knowledge analyzer.

        Args:
            api_key: Anthropic API key (optional, uses env var if not provided)
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY must be set")

        self.client = Anthropic(api_key=self.api_key)
        self.model = "claude-sonnet-4-20250514"
        self.question_history = []

    def track_question(self, question: str, category: str = "general") -> None:
        """
        Track a question asked by new hires.

        Args:
            question: Question text
            category: Question category
        """
        self.question_history.append({
            'question': question,
            'category': category
        })

    def analyze_gaps(self, min_frequency: int = 2) -> Dict[str, Any]:
        """
        Analyze questions to identify documentation gaps.

        Args:
            min_frequency: Minimum times a question must appear

        Returns:
            Dictionary containing identified gaps and recommendations
        """
        if len(self.question_history) < 3:
            return {
                'gaps': [],
                'recommendations': [],
                'message': 'Not enough questions collected yet. Need at least 3 questions.'
            }

        # Group similar questions
        question_themes = self._identify_themes()

        # Find frequently asked questions
        frequent_themes = [
            theme for theme in question_themes
            if theme['frequency'] >= min_frequency
        ]

        # Generate recommendations
        recommendations = self._generate_recommendations(frequent_themes)

        return {
            'gaps': frequent_themes,
            'recommendations': recommendations,
            'total_questions': len(self.question_history),
            'unique_themes': len(question_themes),
        }

    def _identify_themes(self) -> List[Dict[str, Any]]:
        """Identify common themes from questions."""
        # Simple keyword-based grouping
        themes = {}

        keywords_map = {
            'setup': ['setup', 'install', 'configure', 'environment'],
            'deployment': ['deploy', 'release', 'production', 'staging'],
            'code_review': ['review', 'pr', 'pull request', 'merge'],
            'testing': ['test', 'testing', 'qa', 'coverage'],
            'documentation': ['docs', 'documentation', 'readme', 'wiki'],
            'access': ['access', 'permission', 'credentials', 'login'],
            'tools': ['tool', 'software', 'application', 'platform'],
            'process': ['process', 'workflow', 'procedure', 'how do'],
        }

        for q in self.question_history:
            question_lower = q['question'].lower()
            matched = False

            for theme, keywords in keywords_map.items():
                if any(keyword in question_lower for keyword in keywords):
                    if theme not in themes:
                        themes[theme] = {
                            'theme': theme,
                            'questions': [],
                            'frequency': 0
                        }
                    themes[theme]['questions'].append(q['question'])
                    themes[theme]['frequency'] += 1
                    matched = True
                    break

            if not matched:
                if 'other' not in themes:
                    themes['other'] = {
                        'theme': 'other',
                        'questions': [],
                        'frequency': 0
                    }
                themes['other']['questions'].append(q['question'])
                themes['other']['frequency'] += 1

        return sorted(
            list(themes.values()),
            key=lambda x: x['frequency'],
            reverse=True
        )

    def _generate_recommendations(
        self,
        frequent_themes: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """Generate documentation recommendations based on gaps."""
        recommendations = []

        theme_recommendations = {
            'setup': {
                'title': 'Development Environment Setup Guide',
                'description': 'Create comprehensive setup documentation with screenshots and troubleshooting steps',
                'priority': 'high'
            },
            'deployment': {
                'title': 'Deployment Process Documentation',
                'description': 'Document deployment workflows, rollback procedures, and approval processes',
                'priority': 'high'
            },
            'code_review': {
                'title': 'Code Review Guidelines',
                'description': 'Clarify PR process, review expectations, and approval criteria',
                'priority': 'medium'
            },
            'testing': {
                'title': 'Testing Best Practices',
                'description': 'Document testing requirements, coverage expectations, and how to run tests',
                'priority': 'medium'
            },
            'documentation': {
                'title': 'Documentation Standards',
                'description': 'Create guide for where to find and how to update documentation',
                'priority': 'low'
            },
            'access': {
                'title': 'Access Request Process',
                'description': 'Document how to request access to systems, tools, and resources',
                'priority': 'high'
            },
            'tools': {
                'title': 'Engineering Tools Guide',
                'description': 'Catalog of tools used by team with setup instructions and use cases',
                'priority': 'medium'
            },
            'process': {
                'title': 'Team Processes & Workflows',
                'description': 'Document standard workflows, escalation paths, and decision-making processes',
                'priority': 'medium'
            },
        }

        for theme in frequent_themes:
            theme_name = theme['theme']
            if theme_name in theme_recommendations:
                rec = theme_recommendations[theme_name].copy()
                rec['frequency'] = theme['frequency']
                rec['example_questions'] = theme['questions'][:3]
                recommendations.append(rec)

        return sorted(recommendations, key=lambda x: (
            {'high': 0, 'medium': 1, 'low': 2}[x['priority']],
            -x['frequency']
        ))

    def generate_documentation_outline(
        self,
        theme: str,
        questions: List[str]
    ) -> Dict[str, Any]:
        """
        Generate a documentation outline based on questions.

        Args:
            theme: Documentation theme
            questions: List of related questions

        Returns:
            Generated documentation outline
        """
        questions_text = "\n".join(f"- {q}" for q in questions)

        prompt = f"""Based on these frequently asked questions about {theme}, create a documentation outline that would address these concerns:

Questions:
{questions_text}

Please provide:
1. A clear title for the documentation page
2. Main sections with subsections
3. Key topics to cover
4. Suggested examples or tutorials

Format as a structured outline with markdown headers."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1500,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            outline = response.content[0].text

            return {
                'success': True,
                'theme': theme,
                'outline': outline,
                'questions_addressed': len(questions)
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'outline': f"# {theme.title()} Documentation\n\nError generating outline."
            }

    def get_summary(self) -> Dict[str, Any]:
        """Get summary of knowledge analysis."""
        if not self.question_history:
            return {
                'total_questions': 0,
                'message': 'No questions tracked yet'
            }

        categories = Counter(q['category'] for q in self.question_history)

        return {
            'total_questions': len(self.question_history),
            'categories': dict(categories.most_common()),
            'most_common_category': categories.most_common(1)[0] if categories else None,
        }
