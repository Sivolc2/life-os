"""
Claude API adapter for AI-powered profile enrichment.

This adapter handles all interactions with Claude via OpenRouter API.
OpenRouter provides access to multiple AI models including Claude with a unified API.
"""

import os
from typing import Dict, Any, Optional

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    OpenAI = None


class ClaudeAdapter:
    """Adapter for interacting with Claude API via OpenRouter."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize Claude adapter with OpenRouter.

        Args:
            api_key: OpenRouter API key. If not provided, will look for OPENROUTER_API_KEY env var.
            model: Model to use. Defaults to anthropic/claude-3.5-sonnet
        """
        if not OPENAI_AVAILABLE:
            raise ValueError("OpenAI SDK not installed. Install with: pip install openai")

        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY must be set in environment or passed to ClaudeAdapter")

        self.model = model or os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")

        # Initialize OpenAI client pointing to OpenRouter
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=self.api_key,
        )

    def enrich_profile(
        self,
        person_name: str,
        raw_interactions: str,
        current_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Use Claude to extract structured profile information from raw text.

        Args:
            person_name: The name of the person
            raw_interactions: Combined text from all interactions
            current_profile: Current profile data

        Returns:
            Dict containing extracted profile fields
        """
        prompt = self._build_enrichment_prompt(person_name, raw_interactions, current_profile)

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000
            )

            # Parse Claude's response
            response_text = completion.choices[0].message.content
            extracted_data = self._parse_enrichment_response(response_text)

            return extracted_data

        except Exception as e:
            raise RuntimeError(f"Failed to enrich profile with Claude: {str(e)}")

    def _build_enrichment_prompt(
        self,
        person_name: str,
        raw_interactions: str,
        current_profile: Dict[str, Any]
    ) -> str:
        """Build the prompt for profile enrichment."""
        prompt = f"""You are analyzing interactions and mentions of an entity named "{person_name}" to extract structured profile information.

IMPORTANT: First determine if "{person_name}" is actually a person (an individual human) or something else (a concept, practice, title, organization, place, etc.).

Current Profile Data:
- Relationship to user: {current_profile.get('relationship_to_user', 'Unknown')}
- Professional background: {current_profile.get('professional_background', 'Not specified')}
- Key information: {current_profile.get('key_information', 'Not specified')}
- Goals: {current_profile.get('goals', 'Not specified')}
- Interests: {current_profile.get('interests', 'Not specified')}

Raw Interaction Text:
{raw_interactions}

Please analyze the interaction text and provide your response in the following format:

IS_ACTUAL_PERSON: [YES or NO - Is this actually an individual person/human being?]
RELATIONSHIP_TO_USER: [e.g., colleague, friend, family member, mentor, etc. - or NOT_A_PERSON if not actually a person]
PROFESSIONAL_BACKGROUND: [Their job, company, career history, professional skills - or NOT_A_PERSON if not actually a person]
KEY_INFORMATION: [Important facts about them - personality traits, notable characteristics, context about who they are - or NOT_A_PERSON if not actually a person]
GOALS: [Their stated goals, ambitions, things they're working towards - or NOT_A_PERSON if not actually a person]
INTERESTS: [Their hobbies, interests, things they care about - or NOT_A_PERSON if not actually a person]

If this is NOT an actual person (e.g., it's a concept like "Dopamine Detox", a title like "Product Manager", or a practice), set IS_ACTUAL_PERSON to NO and set all other fields to NOT_A_PERSON.

Be concise but informative. If you cannot determine information for a field from the text, write "INSUFFICIENT_DATA" for that field.
"""
        return prompt

    def _parse_enrichment_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Claude's response into structured data."""
        result = {}

        lines = response_text.strip().split('\n')
        current_field = None
        current_value = []

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Check if line starts with a field name
            if line.startswith('IS_ACTUAL_PERSON:'):
                if current_field:
                    result[current_field] = '\n'.join(current_value).strip()
                current_field = 'is_actual_person'
                value = line.split(':', 1)[1].strip().upper()
                # Convert YES/NO to boolean
                result['is_person'] = value == 'YES'
                current_value = []
            elif line.startswith('RELATIONSHIP_TO_USER:'):
                if current_field:
                    result[current_field] = '\n'.join(current_value).strip()
                current_field = 'relationship_to_user'
                current_value = [line.split(':', 1)[1].strip()]
            elif line.startswith('PROFESSIONAL_BACKGROUND:'):
                if current_field:
                    result[current_field] = '\n'.join(current_value).strip()
                current_field = 'professional_background'
                current_value = [line.split(':', 1)[1].strip()]
            elif line.startswith('KEY_INFORMATION:'):
                if current_field:
                    result[current_field] = '\n'.join(current_value).strip()
                current_field = 'key_information'
                current_value = [line.split(':', 1)[1].strip()]
            elif line.startswith('GOALS:'):
                if current_field:
                    result[current_field] = '\n'.join(current_value).strip()
                current_field = 'goals'
                current_value = [line.split(':', 1)[1].strip()]
            elif line.startswith('INTERESTS:'):
                if current_field:
                    result[current_field] = '\n'.join(current_value).strip()
                current_field = 'interests'
                current_value = [line.split(':', 1)[1].strip()]
            elif current_field and current_field != 'is_actual_person':
                # Continuation of previous field
                current_value.append(line)

        # Don't forget the last field
        if current_field and current_field != 'is_actual_person':
            result[current_field] = '\n'.join(current_value).strip()

        # Replace INSUFFICIENT_DATA and NOT_A_PERSON with None
        for key, value in result.items():
            if key == 'is_person':
                continue
            if value in ("INSUFFICIENT_DATA", "NOT_A_PERSON"):
                result[key] = None

        # Default to assuming it's a person if not specified
        if 'is_person' not in result:
            result['is_person'] = True

        return result
