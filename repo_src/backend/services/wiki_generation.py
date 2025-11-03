"""
Wiki Generation Service

This service generates human-readable Markdown wiki pages for each person in the social graph.
The wiki pages are designed to be viewed in tools like Obsidian or any Markdown viewer.
"""

import os
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path


class WikiGenerationService:
    """Generates Markdown wiki pages for person profiles."""

    def __init__(self, output_directory: str = "./wiki_output"):
        """
        Initialize the wiki generation service.

        Args:
            output_directory: Directory where wiki files will be saved
        """
        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(parents=True, exist_ok=True)

    def generate_wiki_page(
        self,
        person_data: Dict[str, Any],
        interactions: Optional[List[Dict[str, Any]]] = None,
        relationships: Optional[List[Dict[str, Any]]] = None
    ) -> str:
        """
        Generate a wiki page for a person.

        Args:
            person_data: Dictionary containing person's profile data
            interactions: List of interaction dictionaries
            relationships: List of relationship dictionaries

        Returns:
            Path to the generated wiki file
        """
        # Build the markdown content
        markdown = self._build_markdown(person_data, interactions, relationships)

        # Create filename from person's name
        filename = self._sanitize_filename(person_data.get("name", "Unknown"))
        filepath = self.output_directory / f"{filename}.md"

        # Write the file
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(markdown)

        return str(filepath)

    def _build_markdown(
        self,
        person_data: Dict[str, Any],
        interactions: Optional[List[Dict[str, Any]]],
        relationships: Optional[List[Dict[str, Any]]]
    ) -> str:
        """Build the markdown content for a person's wiki page."""

        name = person_data.get("name", "Unknown")
        relationship = person_data.get("relationship_to_user", "Unknown")

        # Start building the markdown
        lines = [
            f"# {name}",
            "",
            f"**Relationship:** {relationship}",
            "",
        ]

        # Add metadata section
        lines.extend([
            "## Metadata",
            "",
            f"- **Created:** {self._format_datetime(person_data.get('created_at'))}",
            f"- **Last Updated:** {self._format_datetime(person_data.get('updated_at'))}",
            f"- **Last Interaction:** {self._format_datetime(person_data.get('last_interaction_at'))}",
            "",
        ])

        # Add contact information if available
        email = person_data.get("email")
        phone = person_data.get("phone")
        if email or phone:
            lines.extend([
                "## Contact Information",
                "",
            ])
            if email:
                lines.append(f"- **Email:** {email}")
            if phone:
                lines.append(f"- **Phone:** {phone}")
            lines.append("")

        # Add professional background
        professional_bg = person_data.get("professional_background")
        if professional_bg:
            lines.extend([
                "## Professional Background",
                "",
                professional_bg,
                "",
            ])

        # Add key information
        key_info = person_data.get("key_information")
        if key_info:
            lines.extend([
                "## Key Information",
                "",
                key_info,
                "",
            ])

        # Add goals
        goals = person_data.get("goals")
        if goals:
            lines.extend([
                "## Goals & Aspirations",
                "",
                goals,
                "",
            ])

        # Add interests
        interests = person_data.get("interests")
        if interests:
            lines.extend([
                "## Interests",
                "",
                interests,
                "",
            ])

        # Add profile data (structured information)
        profile_data = person_data.get("profile_data", {})
        if profile_data:
            lines.extend([
                "## Additional Details",
                "",
            ])

            # Topics
            topics = profile_data.get("topics", [])
            if topics:
                topics_str = ", ".join(topics)
                lines.append(f"**Topics:** {topics_str}")
                lines.append("")

            # Recent highlights
            highlights = profile_data.get("recent_highlights")
            if highlights:
                lines.extend([
                    "**Recent Highlights:**",
                    "",
                    highlights,
                    "",
                ])

            # Action items
            action_items = profile_data.get("action_items", [])
            if action_items:
                lines.extend([
                    "### Action Items",
                    "",
                ])
                for item in action_items:
                    priority = item.get("priority", "medium")
                    description = item.get("description", "")
                    deadline = item.get("deadline")

                    priority_emoji = {
                        "high": "🔴",
                        "medium": "🟡",
                        "low": "🟢"
                    }.get(priority, "⚪")

                    deadline_str = f" (Due: {deadline})" if deadline else ""
                    lines.append(f"- {priority_emoji} {description}{deadline_str}")
                lines.append("")

        # Add relationships
        if relationships and len(relationships) > 0:
            lines.extend([
                "## Relationships",
                "",
            ])
            for rel in relationships:
                rel_type = rel.get("relationship_type", "knows")
                related_name = rel.get("related_person_name", "Unknown")
                description = rel.get("description", "")

                rel_line = f"- **{related_name}** ({rel_type})"
                if description:
                    rel_line += f": {description}"
                lines.append(rel_line)
            lines.append("")

        # Add recent interactions
        if interactions and len(interactions) > 0:
            lines.extend([
                "## Recent Interactions",
                "",
            ])

            # Sort interactions by date (most recent first)
            sorted_interactions = sorted(
                interactions,
                key=lambda x: x.get("interaction_date") or x.get("created_at") or "",
                reverse=True
            )

            # Show last 5 interactions
            for interaction in sorted_interactions[:5]:
                date = self._format_datetime(
                    interaction.get("interaction_date") or interaction.get("created_at")
                )
                content = interaction.get("content", "")
                source = interaction.get("source_type", "unknown")

                lines.extend([
                    f"### {date} ({source})",
                    "",
                    content,
                    "",
                ])

            if len(sorted_interactions) > 5:
                lines.append(f"*...and {len(sorted_interactions) - 5} more interactions*")
                lines.append("")

        # Add footer
        lines.extend([
            "---",
            "",
            f"*Generated by LifeOS on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*",
        ])

        return "\n".join(lines)

    def _sanitize_filename(self, name: str) -> str:
        """Sanitize a person's name to create a valid filename."""
        # Replace spaces with underscores
        filename = name.replace(" ", "_")

        # Remove or replace invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, "")

        # Limit length
        filename = filename[:100]

        return filename

    def _format_datetime(self, dt: Any) -> str:
        """Format a datetime object or string for display."""
        if dt is None:
            return "N/A"

        if isinstance(dt, str):
            try:
                dt = datetime.fromisoformat(dt.replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                return dt

        if isinstance(dt, datetime):
            return dt.strftime("%B %d, %Y at %I:%M %p")

        return str(dt)

    def generate_index_page(self, people: List[Dict[str, Any]]) -> str:
        """
        Generate an index page listing all people in the social graph.

        Args:
            people: List of person dictionaries

        Returns:
            Path to the generated index file
        """
        lines = [
            "# LifeOS Social Graph Index",
            "",
            f"*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*",
            "",
            f"Total people: {len(people)}",
            "",
            "## People",
            "",
        ]

        # Sort people by name
        sorted_people = sorted(people, key=lambda p: p.get("name", ""))

        for person in sorted_people:
            name = person.get("name", "Unknown")
            relationship = person.get("relationship_to_user", "Unknown")
            filename = self._sanitize_filename(name)

            lines.append(f"- [{name}]({filename}.md) - {relationship}")

        lines.extend([
            "",
            "---",
            "",
            f"*Generated by LifeOS*",
        ])

        filepath = self.output_directory / "index.md"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return str(filepath)

    def get_output_directory(self) -> str:
        """Get the output directory path."""
        return str(self.output_directory)


# Singleton instance
_wiki_generation_service = None

def get_wiki_generation_service(output_directory: str = "./wiki_output") -> WikiGenerationService:
    """Get the singleton wiki generation service instance."""
    global _wiki_generation_service
    if _wiki_generation_service is None:
        _wiki_generation_service = WikiGenerationService(output_directory)
    return _wiki_generation_service
