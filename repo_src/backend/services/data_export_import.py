"""
Data Export/Import Module

Handles exporting and importing the entire social graph database state as JSON.
Useful for:
- Creating sample data
- Backing up and restoring database state
- Sharing social graph data across environments
"""

import json
from typing import Dict, List, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import select

from repo_src.backend.database.models import Person, Interaction, Relationship


class DataExportImport:
    """Service for exporting and importing database state as JSON."""

    @staticmethod
    def export_to_json(db: Session) -> Dict[str, Any]:
        """
        Export the entire database state to a JSON-serializable dictionary.

        Args:
            db: Database session

        Returns:
            Dictionary with people, interactions, and relationships
        """
        # Export people
        people = db.query(Person).all()
        people_data = []
        for person in people:
            people_data.append({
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
                "last_interaction_at": person.last_interaction_at.isoformat() if person.last_interaction_at else None,
            })

        # Export interactions
        interactions = db.query(Interaction).all()
        interactions_data = []
        for interaction in interactions:
            interactions_data.append({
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
                "updated_at": interaction.updated_at.isoformat() if interaction.updated_at else None,
            })

        # Export relationships
        relationships = db.query(Relationship).all()
        relationships_data = []
        for relationship in relationships:
            relationships_data.append({
                "id": relationship.id,
                "person_id": relationship.person_id,
                "related_person_id": relationship.related_person_id,
                "relationship_type": relationship.relationship_type,
                "description": relationship.description,
                "strength": relationship.strength,
                "created_at": relationship.created_at.isoformat() if relationship.created_at else None,
                "updated_at": relationship.updated_at.isoformat() if relationship.updated_at else None,
            })

        return {
            "version": "1.0",
            "exported_at": datetime.utcnow().isoformat(),
            "stats": {
                "total_people": len(people_data),
                "total_interactions": len(interactions_data),
                "total_relationships": len(relationships_data),
            },
            "people": people_data,
            "interactions": interactions_data,
            "relationships": relationships_data,
        }

    @staticmethod
    def export_to_file(db: Session, file_path: str) -> None:
        """
        Export database state to a JSON file.

        Args:
            db: Database session
            file_path: Path to output JSON file
        """
        data = DataExportImport.export_to_json(db)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    @staticmethod
    def import_from_json(
        db: Session,
        data: Dict[str, Any],
        clear_existing: bool = False,
        preserve_ids: bool = False
    ) -> Dict[str, Any]:
        """
        Import database state from a JSON dictionary.

        Args:
            db: Database session
            data: Dictionary with people, interactions, and relationships
            clear_existing: Whether to clear existing data before import
            preserve_ids: Whether to preserve original IDs (requires clear_existing=True)

        Returns:
            Dictionary with import statistics
        """
        if clear_existing:
            # Clear existing data
            db.query(Relationship).delete()
            db.query(Interaction).delete()
            db.query(Person).delete()
            db.commit()

        # Track ID mappings (old ID -> new ID)
        person_id_map = {}

        # Import people
        people_created = 0
        for person_data in data.get("people", []):
            old_id = person_data["id"]

            # Parse datetime strings
            created_at = datetime.fromisoformat(person_data["created_at"]) if person_data.get("created_at") else None
            updated_at = datetime.fromisoformat(person_data["updated_at"]) if person_data.get("updated_at") else None
            last_interaction_at = datetime.fromisoformat(person_data["last_interaction_at"]) if person_data.get("last_interaction_at") else None

            # Create person
            person = Person(
                name=person_data["name"],
                relationship_to_user=person_data.get("relationship_to_user"),
                professional_background=person_data.get("professional_background"),
                key_information=person_data.get("key_information"),
                goals=person_data.get("goals"),
                interests=person_data.get("interests"),
                email=person_data.get("email"),
                phone=person_data.get("phone"),
                profile_data=person_data.get("profile_data"),
                created_at=created_at,
                updated_at=updated_at,
                last_interaction_at=last_interaction_at,
            )

            # Preserve ID if requested (only works if clear_existing=True)
            if preserve_ids and clear_existing:
                person.id = old_id

            db.add(person)
            db.flush()  # Flush to get the new ID

            person_id_map[old_id] = person.id
            people_created += 1

        db.commit()

        # Import interactions
        interactions_created = 0
        for interaction_data in data.get("interactions", []):
            old_person_id = interaction_data["person_id"]
            new_person_id = person_id_map.get(old_person_id)

            if not new_person_id:
                print(f"Warning: Skipping interaction for unknown person ID {old_person_id}")
                continue

            # Parse datetime strings
            interaction_date = datetime.fromisoformat(interaction_data["interaction_date"]) if interaction_data.get("interaction_date") else None
            created_at = datetime.fromisoformat(interaction_data["created_at"]) if interaction_data.get("created_at") else None
            updated_at = datetime.fromisoformat(interaction_data["updated_at"]) if interaction_data.get("updated_at") else None

            interaction = Interaction(
                person_id=new_person_id,
                source_type=interaction_data.get("source_type"),
                source_id=interaction_data.get("source_id"),
                content=interaction_data["content"],
                context=interaction_data.get("context"),
                sentiment=interaction_data.get("sentiment"),
                topics=interaction_data.get("topics"),
                action_items=interaction_data.get("action_items"),
                interaction_date=interaction_date,
                created_at=created_at,
                updated_at=updated_at,
            )

            db.add(interaction)
            interactions_created += 1

        db.commit()

        # Import relationships
        relationships_created = 0
        for relationship_data in data.get("relationships", []):
            old_person_id = relationship_data["person_id"]
            old_related_person_id = relationship_data["related_person_id"]

            new_person_id = person_id_map.get(old_person_id)
            new_related_person_id = person_id_map.get(old_related_person_id)

            if not new_person_id or not new_related_person_id:
                print(f"Warning: Skipping relationship between unknown person IDs {old_person_id} and {old_related_person_id}")
                continue

            # Parse datetime strings
            created_at = datetime.fromisoformat(relationship_data["created_at"]) if relationship_data.get("created_at") else None
            updated_at = datetime.fromisoformat(relationship_data["updated_at"]) if relationship_data.get("updated_at") else None

            relationship = Relationship(
                person_id=new_person_id,
                related_person_id=new_related_person_id,
                relationship_type=relationship_data.get("relationship_type"),
                description=relationship_data.get("description"),
                strength=relationship_data.get("strength"),
                created_at=created_at,
                updated_at=updated_at,
            )

            db.add(relationship)
            relationships_created += 1

        db.commit()

        return {
            "message": "Data import completed successfully",
            "people_created": people_created,
            "interactions_created": interactions_created,
            "relationships_created": relationships_created,
            "id_mappings": {
                "people": person_id_map
            }
        }

    @staticmethod
    def import_from_file(
        db: Session,
        file_path: str,
        clear_existing: bool = False,
        preserve_ids: bool = False
    ) -> Dict[str, Any]:
        """
        Import database state from a JSON file.

        Args:
            db: Database session
            file_path: Path to input JSON file
            clear_existing: Whether to clear existing data before import
            preserve_ids: Whether to preserve original IDs

        Returns:
            Dictionary with import statistics
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return DataExportImport.import_from_json(db, data, clear_existing, preserve_ids)


# Singleton instance
_data_service = None

def get_data_service() -> DataExportImport:
    """Get the singleton data export/import service instance."""
    global _data_service
    if _data_service is None:
        _data_service = DataExportImport()
    return _data_service
