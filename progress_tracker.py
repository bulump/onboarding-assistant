"""
Progress Tracker
Tracks onboarding progress and completion status.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import os


class ProgressTracker:
    """Tracks new hire onboarding progress."""

    def __init__(self, storage_dir: str = "onboarding_data"):
        """
        Initialize progress tracker.

        Args:
            storage_dir: Directory to store progress data
        """
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)

    def create_profile(
        self,
        name: str,
        role: str,
        start_date: str,
        checklist: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create new hire profile with checklist.

        Args:
            name: New hire name
            role: Job role
            start_date: Start date (YYYY-MM-DD)
            checklist: Generated checklist

        Returns:
            Profile dictionary
        """
        profile_id = self._generate_profile_id(name, start_date)

        profile = {
            'profile_id': profile_id,
            'name': name,
            'role': role,
            'start_date': start_date,
            'created_at': datetime.now().isoformat(),
            'checklist': checklist,
            'progress': self._init_progress(checklist),
            'notes': [],
        }

        self._save_profile(profile)
        return profile

    def update_item_status(
        self,
        profile_id: str,
        week: int,
        item_index: int,
        completed: bool,
        notes: str = ""
    ) -> Dict[str, Any]:
        """
        Update completion status of a checklist item.

        Args:
            profile_id: Profile ID
            week: Week number
            item_index: Index of item in week
            completed: Completion status
            notes: Optional notes

        Returns:
            Updated progress statistics
        """
        profile = self._load_profile(profile_id)

        if not profile:
            raise ValueError(f"Profile {profile_id} not found")

        # Update item status
        week_key = f"week_{week}"
        if week_key not in profile['progress']['weeks']:
            profile['progress']['weeks'][week_key] = {}

        profile['progress']['weeks'][week_key][item_index] = {
            'completed': completed,
            'completed_at': datetime.now().isoformat() if completed else None,
            'notes': notes
        }

        # Recalculate statistics
        profile['progress']['stats'] = self._calculate_stats(profile)

        # Save updated profile
        self._save_profile(profile)

        return profile['progress']['stats']

    def get_progress(self, profile_id: str) -> Dict[str, Any]:
        """
        Get current progress for a profile.

        Args:
            profile_id: Profile ID

        Returns:
            Progress dictionary with statistics
        """
        profile = self._load_profile(profile_id)

        if not profile:
            raise ValueError(f"Profile {profile_id} not found")

        return {
            'profile_id': profile_id,
            'name': profile['name'],
            'role': profile['role'],
            'start_date': profile['start_date'],
            'stats': profile['progress']['stats'],
            'current_week': self._get_current_week(profile['start_date']),
            'completion_by_week': self._get_completion_by_week(profile),
        }

    def add_note(
        self,
        profile_id: str,
        note: str,
        category: str = "general"
    ) -> None:
        """
        Add a note to the profile.

        Args:
            profile_id: Profile ID
            note: Note content
            category: Note category
        """
        profile = self._load_profile(profile_id)

        if not profile:
            raise ValueError(f"Profile {profile_id} not found")

        profile['notes'].append({
            'timestamp': datetime.now().isoformat(),
            'category': category,
            'note': note
        })

        self._save_profile(profile)

    def _init_progress(self, checklist: Dict[str, Any]) -> Dict[str, Any]:
        """Initialize progress tracking structure."""
        return {
            'weeks': {},
            'stats': {
                'total_items': checklist.get('total_items', 0),
                'completed_items': 0,
                'completion_percentage': 0.0,
                'on_track': True,
            }
        }

    def _calculate_stats(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate progress statistics."""
        total_items = profile['checklist'].get('total_items', 0)
        completed_items = 0

        for week_data in profile['progress']['weeks'].values():
            completed_items += sum(
                1 for item in week_data.values()
                if item.get('completed', False)
            )

        completion_percentage = (completed_items / total_items * 100) if total_items > 0 else 0.0

        # Check if on track
        current_week = self._get_current_week(profile['start_date'])
        expected_completion = self._calculate_expected_completion(
            profile['checklist'], current_week
        )
        on_track = completion_percentage >= expected_completion - 10  # 10% tolerance

        return {
            'total_items': total_items,
            'completed_items': completed_items,
            'completion_percentage': round(completion_percentage, 1),
            'on_track': on_track,
            'expected_completion': round(expected_completion, 1),
        }

    def _get_current_week(self, start_date: str) -> int:
        """Calculate current week number."""
        start = datetime.fromisoformat(start_date)
        now = datetime.now()
        days_diff = (now - start).days
        return min((days_diff // 7) + 1, 4)  # Cap at 4 weeks

    def _calculate_expected_completion(
        self,
        checklist: Dict[str, Any],
        current_week: int
    ) -> float:
        """Calculate expected completion percentage for current week."""
        total_items = 0
        expected_completed = 0

        for week_data in checklist.get('checklist', []):
            week_num = week_data['week']
            week_items = len(week_data['items'])
            total_items += week_items

            if week_num < current_week:
                # Past weeks should be completed
                expected_completed += week_items
            elif week_num == current_week:
                # Current week: expect 50% completion
                expected_completed += week_items * 0.5

        return (expected_completed / total_items * 100) if total_items > 0 else 0.0

    def _get_completion_by_week(self, profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get completion statistics by week."""
        weeks_data = []

        for week_info in profile['checklist'].get('checklist', []):
            week_num = week_info['week']
            total_items = len(week_info['items'])

            week_key = f"week_{week_num}"
            completed_count = 0

            if week_key in profile['progress']['weeks']:
                completed_count = sum(
                    1 for item in profile['progress']['weeks'][week_key].values()
                    if item.get('completed', False)
                )

            weeks_data.append({
                'week': week_num,
                'total_items': total_items,
                'completed_items': completed_count,
                'completion_percentage': round(
                    (completed_count / total_items * 100) if total_items > 0 else 0.0,
                    1
                )
            })

        return weeks_data

    def _generate_profile_id(self, name: str, start_date: str) -> str:
        """Generate unique profile ID."""
        name_slug = name.lower().replace(' ', '_')
        return f"{name_slug}_{start_date.replace('-', '')}"

    def _get_profile_path(self, profile_id: str) -> str:
        """Get file path for profile."""
        return os.path.join(self.storage_dir, f"{profile_id}.json")

    def _save_profile(self, profile: Dict[str, Any]) -> None:
        """Save profile to disk."""
        path = self._get_profile_path(profile['profile_id'])
        with open(path, 'w') as f:
            json.dump(profile, f, indent=2)

    def _load_profile(self, profile_id: str) -> Optional[Dict[str, Any]]:
        """Load profile from disk."""
        path = self._get_profile_path(profile_id)

        if not os.path.exists(path):
            return None

        with open(path, 'r') as f:
            return json.load(f)

    def list_profiles(self) -> List[Dict[str, str]]:
        """List all profiles."""
        profiles = []

        if not os.path.exists(self.storage_dir):
            return profiles

        for filename in os.listdir(self.storage_dir):
            if filename.endswith('.json'):
                profile_id = filename[:-5]  # Remove .json
                profile = self._load_profile(profile_id)
                if profile:
                    profiles.append({
                        'profile_id': profile_id,
                        'name': profile['name'],
                        'role': profile['role'],
                        'start_date': profile['start_date'],
                        'completion': profile['progress']['stats']['completion_percentage']
                    })

        return sorted(profiles, key=lambda x: x['start_date'], reverse=True)
