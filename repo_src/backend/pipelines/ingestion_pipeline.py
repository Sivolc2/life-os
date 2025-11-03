"""
Ingestion Pipeline

This pipeline orchestrates the entire process of:
1. Extracting entities (people) from text
2. Creating or updating person records
3. Creating interaction records
4. Optionally enriching profiles with Claude
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func

from repo_src.backend.database.models import Person, Interaction
from repo_src.backend.services.entity_extraction import get_entity_extractor, ExtractedPerson
from repo_src.backend.adapters.claude_adapter import ClaudeAdapter


class IngestionPipeline:
    """Pipeline for ingesting text and building the social graph."""

    def __init__(self):
        """Initialize the ingestion pipeline."""
        self.entity_extractor = get_entity_extractor()
        self.claude_adapter = None

        # Try to initialize Claude adapter for profile enrichment
        try:
            self.claude_adapter = ClaudeAdapter()
        except ValueError:
            print("Warning: Claude adapter not available. Profile enrichment will be limited.")

    async def ingest_text(
        self,
        text: str,
        db: Session,
        source_type: Optional[str] = None,
        source_id: Optional[str] = None,
        interaction_date: Optional[datetime] = None,
        use_claude_extraction: bool = False,
        auto_enrich: bool = True,
        primary_person: Optional[str] = None,
        min_context_words: int = 30
    ) -> Dict[str, Any]:
        """
        Ingest text and extract entities to build the social graph.

        Args:
            text: The text to process
            db: Database session
            source_type: Type of source (e.g., "transcript", "message")
            source_id: ID of the source document
            interaction_date: When the interaction occurred
            use_claude_extraction: Whether to use Claude for entity extraction
            auto_enrich: Whether to automatically enrich profiles after ingestion
            primary_person: Primary person's name (e.g., from filename) to prioritize
            min_context_words: Minimum words of context required to include an entity

        Returns:
            Dictionary with ingestion results
        """
        # Extract entities from text
        entities = self.entity_extractor.extract_entities(
            text=text,
            use_claude=use_claude_extraction
        )

        # If primary_person is specified, ensure it's included and prioritized
        if primary_person:
            # Check if primary person is already in entities
            primary_exists = any(
                e.name.lower() == primary_person.lower() or primary_person.lower() in e.name.lower()
                for e in entities
            )

            # If not found, create an entity for the primary person with the full text as context
            if not primary_exists:
                from repo_src.backend.services.entity_extraction import ExtractedPerson
                entities.insert(0, ExtractedPerson(
                    name=primary_person,
                    context=text[:500] if len(text) > 500 else text,  # First 500 chars
                    confidence=1.0,  # Highest confidence for filename-extracted names
                    start_pos=0,
                    end_pos=len(primary_person)
                ))

        # Filter entities by context quality (minimum word threshold)
        filtered_entities = []
        for entity in entities:
            word_count = len(entity.context.split())
            if word_count >= min_context_words:
                filtered_entities.append(entity)
            else:
                print(f"Skipping entity '{entity.name}' - insufficient context ({word_count} words, need {min_context_words})")

        entities = filtered_entities

        # Deduplicate entities
        entities = self.entity_extractor.deduplicate_entities(entities)

        # Process each entity
        people_created = 0
        people_updated = 0
        interactions_created = 0
        extracted_entities = []

        for entity in entities:
            # Find or create person
            person, is_new = self._find_or_create_person(entity.name, db)

            if is_new:
                people_created += 1
            else:
                people_updated += 1

            # Update last interaction date
            person.last_interaction_at = interaction_date or datetime.utcnow()
            db.commit()

            # Create interaction record
            interaction = Interaction(
                person_id=person.id,
                source_type=source_type,
                source_id=source_id,
                content=entity.context,
                context=text,  # Full text for context
                interaction_date=interaction_date or datetime.utcnow()
            )
            db.add(interaction)
            db.commit()
            interactions_created += 1

            extracted_entities.append({
                "name": entity.name,
                "context": entity.context[:200] + "..." if len(entity.context) > 200 else entity.context,
                "confidence": entity.confidence
            })

            # Auto-enrich profile if enabled and we have Claude adapter
            # Skip enrichment for primary_person (extracted from filename) since we know they're real
            is_primary = primary_person and entity.name.lower() == primary_person.lower()
            if auto_enrich and self.claude_adapter and not is_primary:
                try:
                    await self._enrich_person_profile(person.id, db)
                except Exception as e:
                    print(f"Warning: Failed to enrich profile for {person.name}: {e}")

        return {
            "message": "Text ingestion completed successfully",
            "entities_found": len(entities),
            "people_created": people_created,
            "people_updated": people_updated,
            "interactions_created": interactions_created,
            "extracted_entities": extracted_entities
        }

    def _find_or_create_person(self, name: str, db: Session) -> tuple[Person, bool]:
        """
        Find an existing person by name or create a new one.

        Args:
            name: Person's name
            db: Database session

        Returns:
            Tuple of (Person, is_new)
        """
        # Normalize name for comparison
        normalized_name = ' '.join(name.strip().split()).lower()

        # Try to find existing person with case-insensitive search
        person = (
            db.query(Person)
            .filter(func.lower(Person.name) == normalized_name)
            .first()
        )

        if person:
            return person, False

        # Create new person
        person = Person(name=name.strip())
        db.add(person)
        db.commit()
        db.refresh(person)

        return person, True

    async def _enrich_person_profile(self, person_id: int, db: Session) -> None:
        """
        Enrich a person's profile using Claude.

        Args:
            person_id: ID of the person to enrich
            db: Database session
        """
        if not self.claude_adapter:
            return

        # Fetch person
        person = db.query(Person).filter(Person.id == person_id).first()
        if not person:
            return

        # Fetch recent interactions (limit to last 10 to save on tokens)
        interactions = (
            db.query(Interaction)
            .filter(Interaction.person_id == person_id)
            .order_by(Interaction.interaction_date.desc())
            .limit(10)
            .all()
        )

        if not interactions:
            return

        # Combine interactions into text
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
        for field, value in enriched_data.items():
            if value is not None:  # Only update if we got actual data
                setattr(person, field, value)

        # If enrichment detected this is not a person, mark it
        if 'is_person' in enriched_data:
            person.is_person = enriched_data['is_person']

        db.commit()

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

            if interaction.context and interaction.context != interaction.content:
                # Only add context if it's different from content
                context_preview = interaction.context[:500] + "..." if len(interaction.context) > 500 else interaction.context
                block.append(f"Context: {context_preview}")

            text_blocks.append('\n'.join(block))

        # Join all blocks with separators
        return '\n\n---\n\n'.join(text_blocks)

    async def batch_ingest(
        self,
        text_items: List[Dict[str, Any]],
        db: Session,
        use_claude_extraction: bool = False,
        auto_enrich: bool = True
    ) -> Dict[str, Any]:
        """
        Ingest multiple text items in batch.

        Args:
            text_items: List of dicts with keys: text, source_type, source_id, interaction_date
            db: Database session
            use_claude_extraction: Whether to use Claude for entity extraction
            auto_enrich: Whether to automatically enrich profiles

        Returns:
            Dictionary with batch ingestion results
        """
        total_results = {
            "total_texts_processed": 0,
            "total_entities_found": 0,
            "total_people_created": 0,
            "total_people_updated": 0,
            "total_interactions_created": 0,
            "details": []
        }

        for item in text_items:
            try:
                result = await self.ingest_text(
                    text=item.get("text", ""),
                    db=db,
                    source_type=item.get("source_type"),
                    source_id=item.get("source_id"),
                    interaction_date=item.get("interaction_date"),
                    use_claude_extraction=use_claude_extraction,
                    auto_enrich=auto_enrich,
                    primary_person=item.get("primary_person")
                )

                total_results["total_texts_processed"] += 1
                total_results["total_entities_found"] += result["entities_found"]
                total_results["total_people_created"] += result["people_created"]
                total_results["total_people_updated"] += result["people_updated"]
                total_results["total_interactions_created"] += result["interactions_created"]
                total_results["details"].append({
                    "success": True,
                    "result": result
                })

            except Exception as e:
                total_results["details"].append({
                    "success": False,
                    "error": str(e),
                    "item": item.get("source_id", "unknown")
                })

        return total_results


# Singleton instance
_ingestion_pipeline = None

def get_ingestion_pipeline() -> IngestionPipeline:
    """Get the singleton ingestion pipeline instance."""
    global _ingestion_pipeline
    if _ingestion_pipeline is None:
        _ingestion_pipeline = IngestionPipeline()
    return _ingestion_pipeline
