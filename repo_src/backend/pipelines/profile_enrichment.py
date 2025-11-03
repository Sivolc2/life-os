"""
Profile enrichment pipeline.

This pipeline orchestrates the process of enriching a person's profile
using Claude AI to analyze their interactions.
"""

from typing import List, Dict, Any
from sqlalchemy.orm import Session

from repo_src.backend.database.models import Person, Interaction
from repo_src.backend.adapters.claude_adapter import ClaudeAdapter


class ProfileEnrichmentPipeline:
    """Pipeline for enriching person profiles with AI analysis."""

    def __init__(self, claude_adapter: ClaudeAdapter = None):
        """
        Initialize the pipeline.

        Args:
            claude_adapter: Optional ClaudeAdapter instance. If not provided, creates one.
        """
        self.claude_adapter = claude_adapter or ClaudeAdapter()

    def enrich_person_profile(self, person_id: int, db: Session) -> Dict[str, Any]:
        """
        Enrich a person's profile by analyzing their interactions with Claude.

        Args:
            person_id: ID of the person to enrich
            db: Database session

        Returns:
            Dict with enrichment results including fields updated

        Raises:
            ValueError: If person not found or no interactions available
        """
        # Fetch person from database
        person = db.query(Person).filter(Person.id == person_id).first()
        if not person:
            raise ValueError(f"Person with id {person_id} not found")

        # Fetch all interactions for this person
        interactions = (
            db.query(Interaction)
            .filter(Interaction.person_id == person_id)
            .order_by(Interaction.interaction_date.desc())
            .all()
        )

        if not interactions:
            raise ValueError(f"No interactions found for person {person_id}. Cannot enrich profile without data.")

        # Combine all interaction content
        raw_text = self._combine_interactions(interactions)

        # Get current profile data
        current_profile = {
            'relationship_to_user': person.relationship_to_user,
            'professional_background': person.professional_background,
            'key_information': person.key_information,
            'goals': person.goals,
            'interests': person.interests,
        }

        # Use Claude to extract structured information
        enriched_data = self.claude_adapter.enrich_profile(
            person_name=person.name,
            raw_interactions=raw_text,
            current_profile=current_profile
        )

        # Update person record with enriched data
        fields_updated = []
        for field, value in enriched_data.items():
            if value is not None:  # Only update if we got actual data
                setattr(person, field, value)
                fields_updated.append(field)

        db.commit()
        db.refresh(person)

        return {
            "person_id": person_id,
            "fields_updated": fields_updated,
            "enriched_data": enriched_data
        }

    def _combine_interactions(self, interactions: List[Interaction]) -> str:
        """
        Combine multiple interactions into a single text block for analysis.

        Args:
            interactions: List of Interaction objects

        Returns:
            Combined text string
        """
        text_blocks = []

        for interaction in interactions:
            # Build a block for this interaction
            block = []
            if interaction.interaction_date:
                block.append(f"Date: {interaction.interaction_date.strftime('%Y-%m-%d')}")
            if interaction.source_type:
                block.append(f"Source: {interaction.source_type}")

            block.append(f"Content: {interaction.content}")

            if interaction.context:
                block.append(f"Context: {interaction.context}")

            text_blocks.append('\n'.join(block))

        # Join all blocks with separators
        return '\n\n---\n\n'.join(text_blocks)

    def enrich_all_profiles(self, db: Session, min_interactions: int = 1) -> Dict[str, Any]:
        """
        Enrich all person profiles that have sufficient interaction data.

        Args:
            db: Database session
            min_interactions: Minimum number of interactions required to enrich

        Returns:
            Dict with summary of enrichment results
        """
        # Get all people with sufficient interactions
        people = db.query(Person).all()

        results = {
            "total_people": len(people),
            "enriched": 0,
            "skipped": 0,
            "failed": 0,
            "details": []
        }

        for person in people:
            interaction_count = db.query(Interaction).filter(Interaction.person_id == person.id).count()

            if interaction_count < min_interactions:
                results["skipped"] += 1
                continue

            try:
                result = self.enrich_person_profile(person.id, db)
                results["enriched"] += 1
                results["details"].append({
                    "person_id": person.id,
                    "person_name": person.name,
                    "fields_updated": result["fields_updated"],
                    "success": True
                })
            except Exception as e:
                results["failed"] += 1
                results["details"].append({
                    "person_id": person.id,
                    "person_name": person.name,
                    "error": str(e),
                    "success": False
                })

        return results
