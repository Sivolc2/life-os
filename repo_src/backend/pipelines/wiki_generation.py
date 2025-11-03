"""
Wiki generation pipeline.

This pipeline generates human-readable Markdown wiki pages for people
in the social graph.
"""

import os
from typing import Optional, Dict, Any, List
from pathlib import Path
from datetime import datetime
from sqlalchemy.orm import Session

from repo_src.backend.database.models import Person, Interaction, Relationship


class WikiGenerationPipeline:
    """Pipeline for generating wiki pages from person profiles."""

    def __init__(self, output_dir: str = "./wiki_output"):
        """
        Initialize the wiki generation pipeline.

        Args:
            output_dir: Directory where wiki files will be written
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_person_wiki(self, person_id: int, db: Session) -> str:
        """
        Generate a wiki page for a specific person.

        Args:
            person_id: ID of the person
            db: Database session

        Returns:
            Path to the generated wiki file

        Raises:
            ValueError: If person not found
        """
        # Fetch person from database
        person = db.query(Person).filter(Person.id == person_id).first()
        if not person:
            raise ValueError(f"Person with id {person_id} not found")

        # Fetch related data
        interactions = (
            db.query(Interaction)
            .filter(Interaction.person_id == person_id)
            .order_by(Interaction.interaction_date.desc())
            .limit(10)
            .all()
        )

        relationships_out = (
            db.query(Relationship)
            .filter(Relationship.person_id == person_id)
            .all()
        )

        relationships_in = (
            db.query(Relationship)
            .filter(Relationship.related_person_id == person_id)
            .all()
        )

        # Generate markdown content
        markdown = self._generate_markdown(person, interactions, relationships_out, relationships_in, db)

        # Write to file
        filename = self._sanitize_filename(person.name) + ".md"
        filepath = self.output_dir / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown)

        return str(filepath)

    def generate_all_wikis(self, db: Session) -> Dict[str, Any]:
        """
        Generate wiki pages for all people in the database.

        Args:
            db: Database session

        Returns:
            Dict with summary of generation results
        """
        people = db.query(Person).all()

        results = {
            "total_people": len(people),
            "files_generated": 0,
            "failed": 0,
            "output_dir": str(self.output_dir),
            "files": []
        }

        for person in people:
            try:
                filepath = self.generate_person_wiki(person.id, db)
                results["files_generated"] += 1
                results["files"].append({
                    "person_id": person.id,
                    "person_name": person.name,
                    "filepath": filepath,
                    "success": True
                })
            except Exception as e:
                results["failed"] += 1
                results["files"].append({
                    "person_id": person.id,
                    "person_name": person.name,
                    "error": str(e),
                    "success": False
                })

        # Generate index file
        self._generate_index(people, results["files"])

        return results

    def _generate_markdown(
        self,
        person: Person,
        interactions: List[Interaction],
        relationships_out: List[Relationship],
        relationships_in: List[Relationship],
        db: Session
    ) -> str:
        """Generate the markdown content for a person's wiki page."""

        # Header
        lines = [
            f"# {person.name}",
            "",
            f"*Profile ID: {person.id}*",
            ""
        ]

        # Relationship to user
        if person.relationship_to_user:
            lines.extend([
                "## Relationship to You",
                "",
                person.relationship_to_user,
                ""
            ])

        # Contact information
        if person.email or person.phone:
            lines.append("## Contact Information")
            lines.append("")
            if person.email:
                lines.append(f"- **Email:** {person.email}")
            if person.phone:
                lines.append(f"- **Phone:** {person.phone}")
            lines.append("")

        # Key information
        if person.key_information:
            lines.extend([
                "## Key Information",
                "",
                person.key_information,
                ""
            ])

        # Professional background
        if person.professional_background:
            lines.extend([
                "## Professional Background",
                "",
                person.professional_background,
                ""
            ])

        # Goals
        if person.goals:
            lines.extend([
                "## Goals & Aspirations",
                "",
                person.goals,
                ""
            ])

        # Interests
        if person.interests:
            lines.extend([
                "## Interests & Hobbies",
                "",
                person.interests,
                ""
            ])

        # Relationships
        if relationships_out or relationships_in:
            lines.extend([
                "## Relationships",
                ""
            ])

            if relationships_out:
                for rel in relationships_out:
                    related_person = db.query(Person).filter(Person.id == rel.related_person_id).first()
                    if related_person:
                        rel_desc = f"- **{rel.relationship_type or 'Related to'}:** [{related_person.name}]({self._sanitize_filename(related_person.name)}.md)"
                        if rel.description:
                            rel_desc += f" - {rel.description}"
                        if rel.strength:
                            rel_desc += f" (strength: {rel.strength}/10)"
                        lines.append(rel_desc)

            lines.append("")

        # Recent interactions
        if interactions:
            lines.extend([
                "## Recent Interactions",
                ""
            ])

            for interaction in interactions:
                date_str = interaction.interaction_date.strftime('%Y-%m-%d') if interaction.interaction_date else "Unknown date"
                lines.append(f"### {date_str}")
                if interaction.source_type:
                    lines.append(f"*Source: {interaction.source_type}*")
                lines.append("")
                lines.append(interaction.content)
                if interaction.context:
                    lines.append("")
                    lines.append(f"*Context: {interaction.context}*")
                if interaction.topics:
                    lines.append("")
                    lines.append(f"*Topics: {', '.join(interaction.topics)}*")
                if interaction.action_items:
                    lines.append("")
                    lines.append("**Action Items:**")
                    for item in interaction.action_items:
                        lines.append(f"- {item.get('description', 'Unknown action')}")
                lines.append("")
                lines.append("---")
                lines.append("")

        # Metadata footer
        lines.extend([
            "## Metadata",
            "",
            f"- **Created:** {person.created_at.strftime('%Y-%m-%d %H:%M:%S')}",
            f"- **Last Updated:** {person.updated_at.strftime('%Y-%m-%d %H:%M:%S')}"
        ])

        if person.last_interaction_at:
            lines.append(f"- **Last Interaction:** {person.last_interaction_at.strftime('%Y-%m-%d %H:%M:%S')}")

        lines.extend([
            "",
            "---",
            "",
            f"*Generated by LifeOS on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"
        ])

        return '\n'.join(lines)

    def _generate_index(self, people: List[Person], file_results: List[Dict[str, Any]]) -> str:
        """Generate an index page listing all people."""

        lines = [
            "# LifeOS Social Graph - People Index",
            "",
            f"Total people in graph: {len(people)}",
            "",
            "## All People",
            ""
        ]

        # Group by relationship type
        by_relationship = {}
        for person in people:
            rel_type = person.relationship_to_user or "Unknown"
            if rel_type not in by_relationship:
                by_relationship[rel_type] = []
            by_relationship[rel_type].append(person)

        # Output grouped listings
        for rel_type in sorted(by_relationship.keys()):
            lines.append(f"### {rel_type}")
            lines.append("")
            for person in sorted(by_relationship[rel_type], key=lambda p: p.name):
                lines.append(f"- [{person.name}]({self._sanitize_filename(person.name)}.md)")
            lines.append("")

        # Footer
        lines.extend([
            "---",
            "",
            f"*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"
        ])

        index_path = self.output_dir / "index.md"
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

        return str(index_path)

    def _sanitize_filename(self, name: str) -> str:
        """Convert a person's name into a safe filename."""
        # Replace spaces with underscores, remove special characters
        safe_name = name.replace(' ', '_')
        safe_name = ''.join(c for c in safe_name if c.isalnum() or c in ('_', '-'))
        return safe_name
