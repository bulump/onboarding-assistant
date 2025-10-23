"""
Checklist Generator
Creates personalized onboarding checklists based on role and tech stack.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import yaml
import os


class ChecklistGenerator:
    """Generates personalized onboarding checklists."""

    def __init__(self):
        """Initialize checklist generator with templates."""
        self.templates = self._load_templates()

    def generate_checklist(
        self,
        role: str,
        tech_stack: List[str],
        start_date: datetime = None,
        duration_weeks: int = 4
    ) -> Dict[str, Any]:
        """
        Generate personalized onboarding checklist.

        Args:
            role: Job role/title
            tech_stack: List of technologies
            start_date: Start date (defaults to today)
            duration_weeks: Onboarding period in weeks

        Returns:
            Dictionary containing checklist organized by week
        """
        start_date = start_date or datetime.now()

        # Get base checklist for role
        base_items = self._get_role_checklist(role)

        # Add tech-stack specific items
        tech_items = self._get_tech_stack_items(tech_stack)

        # Organize by week/timeline
        checklist = self._organize_by_timeline(
            base_items + tech_items,
            start_date,
            duration_weeks
        )

        return {
            'role': role,
            'tech_stack': tech_stack,
            'start_date': start_date.strftime('%Y-%m-%d'),
            'duration_weeks': duration_weeks,
            'checklist': checklist,
            'total_items': sum(len(week['items']) for week in checklist),
        }

    def _get_role_checklist(self, role: str) -> List[Dict[str, Any]]:
        """Get base checklist items for a role."""
        role_lower = role.lower()

        # Common items for all roles
        common = [
            {
                'title': 'Complete HR onboarding paperwork',
                'category': 'Administrative',
                'priority': 'high',
                'week': 1,
                'estimated_time': '1 hour'
            },
            {
                'title': 'Set up company email and calendar',
                'category': 'Setup',
                'priority': 'high',
                'week': 1,
                'estimated_time': '30 minutes'
            },
            {
                'title': 'Join team Slack/communication channels',
                'category': 'Setup',
                'priority': 'high',
                'week': 1,
                'estimated_time': '15 minutes'
            },
            {
                'title': 'Schedule 1:1 with manager',
                'category': 'Team',
                'priority': 'high',
                'week': 1,
                'estimated_time': '30 minutes'
            },
            {
                'title': 'Meet team members (virtual coffee chats)',
                'category': 'Team',
                'priority': 'medium',
                'week': 1,
                'estimated_time': '3 hours'
            },
        ]

        # Engineer-specific items
        if 'engineer' in role_lower or 'developer' in role_lower:
            engineering = [
                {
                    'title': 'Set up development environment',
                    'category': 'Technical Setup',
                    'priority': 'high',
                    'week': 1,
                    'estimated_time': '4 hours'
                },
                {
                    'title': 'Clone main repositories',
                    'category': 'Technical Setup',
                    'priority': 'high',
                    'week': 1,
                    'estimated_time': '30 minutes'
                },
                {
                    'title': 'Get access to staging environment',
                    'category': 'Access',
                    'priority': 'high',
                    'week': 1,
                    'estimated_time': '1 hour'
                },
                {
                    'title': 'Run application locally',
                    'category': 'Technical Setup',
                    'priority': 'high',
                    'week': 1,
                    'estimated_time': '2 hours'
                },
                {
                    'title': 'Review coding standards and style guide',
                    'category': 'Documentation',
                    'priority': 'medium',
                    'week': 1,
                    'estimated_time': '1 hour'
                },
                {
                    'title': 'Complete first "good first issue" task',
                    'category': 'Development',
                    'priority': 'high',
                    'week': 2,
                    'estimated_time': '8 hours'
                },
                {
                    'title': 'Submit first pull request',
                    'category': 'Development',
                    'priority': 'high',
                    'week': 2,
                    'estimated_time': '1 hour'
                },
                {
                    'title': 'Review team architecture documentation',
                    'category': 'Documentation',
                    'priority': 'medium',
                    'week': 2,
                    'estimated_time': '3 hours'
                },
                {
                    'title': 'Understand CI/CD pipeline',
                    'category': 'Technical',
                    'priority': 'medium',
                    'week': 2,
                    'estimated_time': '2 hours'
                },
                {
                    'title': 'Complete assigned feature/bug fix',
                    'category': 'Development',
                    'priority': 'high',
                    'week': 3,
                    'estimated_time': '16 hours'
                },
                {
                    'title': 'Review production monitoring dashboards',
                    'category': 'Technical',
                    'priority': 'medium',
                    'week': 3,
                    'estimated_time': '1 hour'
                },
                {
                    'title': 'Shadow on-call engineer',
                    'category': 'Operational',
                    'priority': 'medium',
                    'week': 4,
                    'estimated_time': '4 hours'
                },
                {
                    'title': 'Deploy code to production',
                    'category': 'Development',
                    'priority': 'high',
                    'week': 4,
                    'estimated_time': '2 hours'
                },
            ]
            common.extend(engineering)

        # Manager-specific items
        if 'manager' in role_lower or 'lead' in role_lower:
            management = [
                {
                    'title': 'Schedule 1:1s with all direct reports',
                    'category': 'Team',
                    'priority': 'high',
                    'week': 1,
                    'estimated_time': '2 hours'
                },
                {
                    'title': 'Review team OKRs and goals',
                    'category': 'Planning',
                    'priority': 'high',
                    'week': 1,
                    'estimated_time': '2 hours'
                },
                {
                    'title': 'Understand hiring pipeline and needs',
                    'category': 'Hiring',
                    'priority': 'medium',
                    'week': 2,
                    'estimated_time': '1 hour'
                },
                {
                    'title': 'Review team performance metrics',
                    'category': 'Management',
                    'priority': 'medium',
                    'week': 2,
                    'estimated_time': '2 hours'
                },
            ]
            common.extend(management)

        return common

    def _get_tech_stack_items(self, tech_stack: List[str]) -> List[Dict[str, Any]]:
        """Get tech-stack specific checklist items."""
        items = []

        for tech in tech_stack:
            tech_lower = tech.lower()

            # Python-specific
            if 'python' in tech_lower:
                items.extend([
                    {
                        'title': 'Set up Python virtual environment',
                        'category': 'Technical Setup',
                        'priority': 'high',
                        'week': 1,
                        'estimated_time': '30 minutes'
                    },
                    {
                        'title': 'Install and configure linters (pylint, black)',
                        'category': 'Technical Setup',
                        'priority': 'medium',
                        'week': 1,
                        'estimated_time': '30 minutes'
                    },
                ])

            # React/Frontend
            if 'react' in tech_lower or 'javascript' in tech_lower or 'typescript' in tech_lower:
                items.extend([
                    {
                        'title': 'Set up Node.js and npm/yarn',
                        'category': 'Technical Setup',
                        'priority': 'high',
                        'week': 1,
                        'estimated_time': '30 minutes'
                    },
                    {
                        'title': 'Configure ESLint and Prettier',
                        'category': 'Technical Setup',
                        'priority': 'medium',
                        'week': 1,
                        'estimated_time': '30 minutes'
                    },
                ])

            # AWS
            if 'aws' in tech_lower:
                items.append({
                    'title': 'Get AWS console access and configure CLI',
                    'category': 'Access',
                    'priority': 'high',
                    'week': 1,
                    'estimated_time': '1 hour'
                })

            # Docker
            if 'docker' in tech_lower:
                items.append({
                    'title': 'Install Docker and run local containers',
                    'category': 'Technical Setup',
                    'priority': 'high',
                    'week': 1,
                    'estimated_time': '1 hour'
                })

            # Kubernetes
            if 'kubernetes' in tech_lower or 'k8s' in tech_lower:
                items.append({
                    'title': 'Set up kubectl and cluster access',
                    'category': 'Access',
                    'priority': 'medium',
                    'week': 2,
                    'estimated_time': '1 hour'
                })

        return items

    def _organize_by_timeline(
        self,
        items: List[Dict[str, Any]],
        start_date: datetime,
        duration_weeks: int
    ) -> List[Dict[str, Any]]:
        """Organize checklist items by week."""
        organized = []

        for week_num in range(1, duration_weeks + 1):
            week_start = start_date + timedelta(weeks=week_num - 1)
            week_end = week_start + timedelta(days=6)

            week_items = [
                item for item in items
                if item.get('week', 1) == week_num
            ]

            # Sort by priority
            priority_order = {'high': 0, 'medium': 1, 'low': 2}
            week_items.sort(key=lambda x: priority_order.get(x.get('priority', 'medium'), 1))

            organized.append({
                'week': week_num,
                'start_date': week_start.strftime('%Y-%m-%d'),
                'end_date': week_end.strftime('%Y-%m-%d'),
                'items': week_items,
                'estimated_hours': sum(
                    self._parse_time(item.get('estimated_time', '0 hours'))
                    for item in week_items
                )
            })

        return organized

    def _parse_time(self, time_str: str) -> float:
        """Parse time string to hours (e.g., '2 hours' -> 2.0)."""
        try:
            parts = time_str.lower().split()
            value = float(parts[0])
            if 'minute' in parts[1]:
                return value / 60
            return value
        except:
            return 0.0

    def _load_templates(self) -> Dict[str, Any]:
        """Load checklist templates from file (if exists)."""
        # Placeholder for future YAML template loading
        return {}
