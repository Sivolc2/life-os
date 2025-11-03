"""
State Management Service

This service handles export/import of the entire database state to/from JSON files.
This enables:
- Persisting data as files to avoid re-running expensive operations
- Pre-loading sample data
- Backing up and restoring the social graph
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from repo_src.backend.database.models import Person, Interaction, Relationship


class StateManager:
    """Manages import/export of database state to JSON files."""

    def __init__(self, data_directory: str = "./data_state"):
        """
        Initialize the state manager.

        Args:
            data_directory: Directory where state files will be saved
        """
        self.data_directory = Path(data_directory)
        self.data_directory.mkdir(parents=True, exist_ok=True)
        self.state_file = self.data_directory / "lifeos_state.json"

    def export_state(self, db: Session, output_file: Optional[str] = None) -> str:
        """
        Export the entire database state to a JSON file.

        Args:
            db: Database session
            output_file: Optional custom output file path

        Returns:
            Path to the exported state file
        """
        # Query all data
        people = db.query(Person).all()
        interactions = db.query(Interaction).all()
        relationships = db.query(Relationship).all()

        # Convert to dictionaries
        state = {
            "exported_at": datetime.now().isoformat(),
            "version": "1.0",
            "people": [self._person_to_dict(p) for p in people],
            "interactions": [self._interaction_to_dict(i) for i in interactions],
            "relationships": [self._relationship_to_dict(r) for r in relationships],
            "stats": {
                "total_people": len(people),
                "total_interactions": len(interactions),
                "total_relationships": len(relationships)
            }
        }

        # Write to file
        output_path = Path(output_file) if output_file else self.state_file
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)

        print(f"State exported to: {output_path}")
        return str(output_path)

    def import_state(
        self,
        db: Session,
        input_file: Optional[str] = None,
        clear_existing: bool = False
    ) -> Dict[str, Any]:
        """
        Import database state from a JSON file.

        Args:
            db: Database session
            input_file: Optional custom input file path
            clear_existing: Whether to clear existing data before import

        Returns:
            Dictionary with import statistics
        """
        input_path = Path(input_file) if input_file else self.state_file

        if not input_path.exists():
            raise FileNotFoundError(f"State file not found: {input_path}")

        # Load state
        with open(input_path, "r", encoding="utf-8") as f:
            state = json.load(f)

        # Clear existing data if requested
        if clear_existing:
            db.query(Relationship).delete()
            db.query(Interaction).delete()
            db.query(Person).delete()
            db.commit()

        # Track statistics
        stats = {
            "people_imported": 0,
            "people_skipped": 0,
            "interactions_imported": 0,
            "relationships_imported": 0
        }

        # Import people first (to establish IDs)
        person_id_map = {}  # Maps old IDs to new IDs
        for person_data in state.get("people", []):
            # Check if person already exists by name
            existing = db.query(Person).filter(Person.name == person_data["name"]).first()

            if existing and not clear_existing:
                # Update existing person
                person_id_map[person_data["id"]] = existing.id
                self._update_person(existing, person_data)
                stats["people_skipped"] += 1
            else:
                # Create new person
                new_person = self._dict_to_person(person_data)
                db.add(new_person)
                db.flush()  # Get the new ID
                person_id_map[person_data["id"]] = new_person.id
                stats["people_imported"] += 1

        db.commit()

        # Import interactions
        for interaction_data in state.get("interactions", []):
            # Map to new person ID
            old_person_id = interaction_data["person_id"]
            if old_person_id in person_id_map:
                interaction_data["person_id"] = person_id_map[old_person_id]
                new_interaction = self._dict_to_interaction(interaction_data)
                db.add(new_interaction)
                stats["interactions_imported"] += 1

        db.commit()

        # Import relationships
        for rel_data in state.get("relationships", []):
            # Map to new person IDs
            old_person_id = rel_data["person_id"]
            old_related_id = rel_data["related_person_id"]

            if old_person_id in person_id_map and old_related_id in person_id_map:
                rel_data["person_id"] = person_id_map[old_person_id]
                rel_data["related_person_id"] = person_id_map[old_related_id]
                new_relationship = self._dict_to_relationship(rel_data)
                db.add(new_relationship)
                stats["relationships_imported"] += 1

        db.commit()

        print(f"State imported from: {input_path}")
        print(f"Statistics: {stats}")
        return stats

    def state_exists(self) -> bool:
        """Check if a state file exists."""
        return self.state_file.exists()

    def get_state_file_path(self) -> str:
        """Get the default state file path."""
        return str(self.state_file)

    # Helper methods for conversion

    def _person_to_dict(self, person: Person) -> Dict[str, Any]:
        """Convert a Person model to a dictionary."""
        return {
            "id": person.id,
            "name": person.name,
            "relationship_to_user": person.relationship_to_user,
            "professional_background": person.professional_background,
            "key_information": person.key_information,
            "goals": person.goals,
            "interests": person.interests,
            "email": person.email,
            "phone": person.phone,
            "profile_data": person.profile_data,
            "created_at": person.created_at.isoformat() if person.created_at else None,
            "updated_at": person.updated_at.isoformat() if person.updated_at else None,
            "last_interaction_at": person.last_interaction_at.isoformat() if person.last_interaction_at else None
        }

    def _interaction_to_dict(self, interaction: Interaction) -> Dict[str, Any]:
        """Convert an Interaction model to a dictionary."""
        return {
            "id": interaction.id,
            "person_id": interaction.person_id,
            "source_type": interaction.source_type,
            "source_id": interaction.source_id,
            "content": interaction.content,
            "context": interaction.context,
            "sentiment": interaction.sentiment,
            "topics": interaction.topics,
            "action_items": interaction.action_items,
            "interaction_date": interaction.interaction_date.isoformat() if interaction.interaction_date else None,
            "created_at": interaction.created_at.isoformat() if interaction.created_at else None,
            "updated_at": interaction.updated_at.isoformat() if interaction.updated_at else None
        }

    def _relationship_to_dict(self, relationship: Relationship) -> Dict[str, Any]:
        """Convert a Relationship model to a dictionary."""
        return {
            "id": relationship.id,
            "person_id": relationship.person_id,
            "related_person_id": relationship.related_person_id,
            "relationship_type": relationship.relationship_type,
            "description": relationship.description,
            "strength": relationship.strength,
            "created_at": relationship.created_at.isoformat() if relationship.created_at else None,
            "updated_at": relationship.updated_at.isoformat() if relationship.updated_at else None
        }

    def _dict_to_person(self, data: Dict[str, Any]) -> Person:
        """Convert a dictionary to a Person model."""
        return Person(
            name=data["name"],
            relationship_to_user=data.get("relationship_to_user"),
            professional_background=data.get("professional_background"),
            key_information=data.get("key_information"),
            goals=data.get("goals"),
            interests=data.get("interests"),
            email=data.get("email"),
            phone=data.get("phone"),
            profile_data=data.get("profile_data"),
            last_interaction_at=self._parse_datetime(data.get("last_interaction_at"))
        )

    def _update_person(self, person: Person, data: Dict[str, Any]):
        """Update an existing person with data from dictionary."""
        person.relationship_to_user = data.get("relationship_to_user") or person.relationship_to_user
        person.professional_background = data.get("professional_background") or person.professional_background
        person.key_information = data.get("key_information") or person.key_information
        person.goals = data.get("goals") or person.goals
        person.interests = data.get("interests") or person.interests
        person.email = data.get("email") or person.email
        person.phone = data.get("phone") or person.phone
        if data.get("profile_data"):
            person.profile_data = data["profile_data"]
        if data.get("last_interaction_at"):
            person.last_interaction_at = self._parse_datetime(data["last_interaction_at"])

    def _dict_to_interaction(self, data: Dict[str, Any]) -> Interaction:
        """Convert a dictionary to an Interaction model."""
        return Interaction(
            person_id=data["person_id"],
            source_type=data.get("source_type"),
            source_id=data.get("source_id"),
            content=data["content"],
            context=data.get("context"),
            sentiment=data.get("sentiment"),
            topics=data.get("topics"),
            action_items=data.get("action_items"),
            interaction_date=self._parse_datetime(data.get("interaction_date"))
        )

    def _dict_to_relationship(self, data: Dict[str, Any]) -> Relationship:
        """Convert a dictionary to a Relationship model."""
        return Relationship(
            person_id=data["person_id"],
            related_person_id=data["related_person_id"],
            relationship_type=data.get("relationship_type"),
            description=data.get("description"),
            strength=data.get("strength")
        )

    def _parse_datetime(self, dt_str: Optional[str]) -> Optional[datetime]:
        """Parse an ISO format datetime string."""
        if dt_str:
            try:
                return datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                return None
        return None


# Singleton instance
_state_manager = None

def get_state_manager(data_directory: str = "./data_state") -> StateManager:
    """Get the singleton state manager instance."""
    global _state_manager
    if _state_manager is None:
        _state_manager = StateManager(data_directory)
    return _state_manager
