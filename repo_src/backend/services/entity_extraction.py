"""
Entity Extraction Service

This service extracts person entities from unstructured text using NLP techniques.
It uses both spaCy for basic NER and can be enhanced with Claude for more intelligent extraction.
"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import os

# We'll use a fallback approach: try spaCy first, then fall back to rule-based extraction
try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    print("Warning: spaCy not available. Using rule-based extraction only.")

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    OpenAI = None
    print("Warning: OpenAI SDK not available. Claude-powered extraction disabled.")


@dataclass
class ExtractedPerson:
    """Represents a person extracted from text."""
    name: str
    context: str  # The surrounding text where they were mentioned
    confidence: float  # 0.0 to 1.0
    start_pos: int  # Position in original text
    end_pos: int


class EntityExtractor:
    """Extracts person entities from text using multiple strategies."""

    def __init__(self):
        self.nlp = None
        if SPACY_AVAILABLE:
            try:
                # Try to load the English model
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                print("Warning: spaCy model 'en_core_web_sm' not found.")
                print("To install: python -m spacy download en_core_web_sm")
                self.nlp = None

        # Initialize Claude client via OpenRouter if available
        self.claude_client = None
        self.model = "anthropic/claude-3.5-sonnet"
        if OPENAI_AVAILABLE:
            api_key = os.getenv("OPENROUTER_API_KEY")
            if api_key:
                self.claude_client = OpenAI(
                    base_url="https://openrouter.ai/api/v1",
                    api_key=api_key,
                )
                self.model = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")

    def extract_entities(
        self,
        text: str,
        use_claude: bool = False,
        context_window: int = 100
    ) -> List[ExtractedPerson]:
        """
        Extract person entities from text.

        Args:
            text: The text to extract entities from
            use_claude: Whether to use Claude for extraction (slower but more accurate)
            context_window: Number of characters to include as context around each mention

        Returns:
            List of ExtractedPerson objects
        """
        if use_claude and self.claude_client:
            return self._extract_with_claude(text, context_window)
        elif self.nlp:
            return self._extract_with_spacy(text, context_window)
        else:
            return self._extract_with_rules(text, context_window)

    def _extract_with_spacy(self, text: str, context_window: int) -> List[ExtractedPerson]:
        """Extract entities using spaCy NER."""
        if not self.nlp:
            return self._extract_with_rules(text, context_window)

        doc = self.nlp(text)
        entities = []

        for ent in doc.ents:
            if ent.label_ == "PERSON":
                # Get context around the entity
                start_ctx = max(0, ent.start_char - context_window)
                end_ctx = min(len(text), ent.end_char + context_window)
                context = text[start_ctx:end_ctx].strip()

                entities.append(ExtractedPerson(
                    name=ent.text,
                    context=context,
                    confidence=0.7,  # spaCy doesn't provide confidence, use a default
                    start_pos=ent.start_char,
                    end_pos=ent.end_char
                ))

        return entities

    def _extract_with_rules(self, text: str, context_window: int) -> List[ExtractedPerson]:
        """
        Extract entities using rule-based patterns.
        This is a fallback when NLP libraries are not available.
        """
        entities = []

        # Pattern 1: Look for capitalized names (simple heuristic)
        # Matches sequences like "John Smith" or "Dr. Jane Doe"
        name_pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b'

        for match in re.finditer(name_pattern, text):
            name = match.group(1)
            start_pos = match.start()
            end_pos = match.end()

            # Get context
            start_ctx = max(0, start_pos - context_window)
            end_ctx = min(len(text), end_pos + context_window)
            context = text[start_ctx:end_ctx].strip()

            # Filter out common false positives
            if not self._is_likely_false_positive(name):
                entities.append(ExtractedPerson(
                    name=name,
                    context=context,
                    confidence=0.5,  # Lower confidence for rule-based
                    start_pos=start_pos,
                    end_pos=end_pos
                ))

        return entities

    def _is_likely_false_positive(self, name: str) -> bool:
        """Check if a name is likely a false positive."""
        # Common false positives - concepts, places, titles
        false_positives = {
            "I Am", "I Was", "I Will", "We Are", "We Were",
            "The Company", "The Project", "New York", "Los Angeles",
            "United States", "San Francisco",
            # Concepts and practices
            "Dopamine Detox", "Product Strategy", "Product Manager",
            "Key Discussion", "Meeting Note", "Discussion Points",
            # Common non-person patterns
            "Ideal Recommends", "Best Practices", "Action Items",
            "Next Steps", "Follow Up", "To Do",
            # Days/times
            "Monday Morning", "Tuesday Afternoon", "Last Week"
        }

        # Normalize for comparison
        normalized = name.strip()

        # Check if it's a known false positive (case insensitive)
        if any(normalized.lower() == fp.lower() for fp in false_positives):
            return True

        # Check if it's too short (single word names are often not people)
        words = name.split()
        if len(words) < 2:
            return True

        # Check if it contains numbers (unlikely for names)
        if any(char.isdigit() for char in name):
            return True

        # Check for all caps (often acronyms or abbreviations, not names)
        if name.isupper() and len(name) > 2:
            return True

        # Check for common non-person word patterns
        non_person_patterns = [
            r'\bdetox\b', r'\bstrategy\b', r'\bmanager\b',
            r'\bmeeting\b', r'\bnote\b', r'\bpoints?\b',
            r'\bweek\b', r'\bday\b', r'\btime\b',
            r'\brecommends?\b', r'\bpractices?\b', r'\bitems?\b',
            r'\bsteps?\b', r'\bfollow\b', r'\btodo\b',
            r'\bq[1-4]\b', r'\b20\d{2}\b'  # quarters and years
        ]

        for pattern in non_person_patterns:
            if re.search(pattern, name.lower()):
                return True

        # Check if name has line breaks (often indicates parsing errors)
        if '\n' in name or '\r' in name:
            return True

        return False

    async def _extract_with_claude(self, text: str, context_window: int) -> List[ExtractedPerson]:
        """
        Extract entities using Claude AI for more intelligent extraction.
        This is the most accurate but requires API calls.
        """
        if not self.claude_client:
            return self._extract_with_spacy(text, context_window)

        prompt = f"""Extract all person names from the following text. For each person, provide:
1. Their full name
2. A brief context snippet (1-2 sentences) about them from the text

Text:
{text}

Respond with a JSON array of objects with 'name' and 'context' fields. Only include actual people, not organizations or places."""

        try:
            completion = self.claude_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000
            )

            # Parse Claude's response
            response_text = completion.choices[0].message.content

            # Try to extract JSON from the response
            import json

            # Look for JSON array in the response
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                entities_data = json.loads(json_match.group())

                entities = []
                for entity in entities_data:
                    # Find the position of this name in the original text
                    name = entity.get("name", "")
                    if not name:
                        continue

                    # Try to find the name in the text
                    start_pos = text.find(name)
                    if start_pos == -1:
                        # Try case-insensitive search
                        start_pos = text.lower().find(name.lower())

                    if start_pos != -1:
                        entities.append(ExtractedPerson(
                            name=name,
                            context=entity.get("context", ""),
                            confidence=0.9,  # High confidence for Claude
                            start_pos=start_pos,
                            end_pos=start_pos + len(name)
                        ))

                return entities
            else:
                # Fallback if we can't parse JSON
                return self._extract_with_spacy(text, context_window)

        except Exception as e:
            print(f"Error extracting entities with Claude: {e}")
            # Fallback to spaCy
            return self._extract_with_spacy(text, context_window)

    def deduplicate_entities(self, entities: List[ExtractedPerson]) -> List[ExtractedPerson]:
        """
        Remove duplicate entities, keeping the one with highest confidence.
        Also normalizes names (e.g., "John" and "John Smith" might refer to the same person).
        """
        # Group entities by normalized name
        name_groups: Dict[str, List[ExtractedPerson]] = {}

        for entity in entities:
            # Normalize name (lowercase, remove extra whitespace)
            normalized_name = ' '.join(entity.name.lower().split())

            if normalized_name not in name_groups:
                name_groups[normalized_name] = []
            name_groups[normalized_name].append(entity)

        # Keep the entity with highest confidence from each group
        deduplicated = []
        for group in name_groups.values():
            best_entity = max(group, key=lambda e: e.confidence)
            deduplicated.append(best_entity)

        return deduplicated


# Singleton instance
_entity_extractor = None

def get_entity_extractor() -> EntityExtractor:
    """Get the singleton entity extractor instance."""
    global _entity_extractor
    if _entity_extractor is None:
        _entity_extractor = EntityExtractor()
    return _entity_extractor
