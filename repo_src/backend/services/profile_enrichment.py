"""
Profile Enrichment Service

This service uses Claude to analyze raw text interactions and extract structured profile information.
It takes all interactions for a person and intelligently populates their profile fields.
"""

import os
import json
from typing import Dict, List, Optional, Any
from datetime import datetime

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    OpenAI = None
    print("Warning: OpenAI SDK not available. Profile enrichment disabled.")


class ProfileEnrichmentService:
    """Enriches person profiles using Claude AI via OpenRouter."""

    def __init__(self):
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

    async def enrich_profile(
        self,
        person_name: str,
        interactions: List[str],
        current_profile: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Enrich a person's profile based on their interactions.

        Args:
            person_name: Name of the person
            interactions: List of text snippets where the person was mentioned
            current_profile: Existing profile data (if any)

        Returns:
            Dictionary with enriched profile fields
        """
        if not self.claude_client:
            return self._fallback_enrichment(person_name, interactions, current_profile)

        # Combine all interactions into context
        combined_context = "\n\n".join([
            f"Interaction {i+1}:\n{interaction}"
            for i, interaction in enumerate(interactions)
        ])

        # Build the enrichment prompt
        prompt = self._build_enrichment_prompt(person_name, combined_context, current_profile)

        try:
            completion = self.claude_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=4000
            )

            response_text = completion.choices[0].message.content

            # Parse the JSON response
            enriched_data = self._parse_enrichment_response(response_text)

            return enriched_data

        except Exception as e:
            print(f"Error enriching profile with Claude: {e}")
            return self._fallback_enrichment(person_name, interactions, current_profile)

    def _build_enrichment_prompt(
        self,
        person_name: str,
        context: str,
        current_profile: Optional[Dict[str, Any]]
    ) -> str:
        """Build the prompt for Claude to enrich the profile."""

        current_profile_str = ""
        if current_profile:
            current_profile_str = f"\n\nCurrent profile data:\n{json.dumps(current_profile, indent=2)}"

        prompt = f"""You are analyzing interactions to build a comprehensive profile for a person named "{person_name}".

Based on the interactions below, extract and structure the following information:

1. **relationship_to_user**: What is this person's relationship to me (the user)? (e.g., "colleague", "friend", "family member", "client", "mentor")

2. **professional_background**: What do we know about their professional work, career, job title, company, or expertise?

3. **key_information**: Any important facts, characteristics, or notable information about them (personality traits, habits, preferences, etc.)

4. **goals**: What are their stated goals, aspirations, or objectives (professional or personal)?

5. **interests**: What are their hobbies, interests, or things they're passionate about?

6. **email**: Their email address if mentioned

7. **phone**: Their phone number if mentioned

8. **topics**: What topics do they frequently discuss or are associated with?

9. **recent_highlights**: Summary of recent notable interactions or developments

10. **action_items**: Any commitments, follow-ups, or things that need to be done related to this person
{current_profile_str}

Interactions:
{context}

Please respond with a JSON object containing these fields. Only include fields where you found relevant information. If you're updating existing data, preserve information that's still relevant and add new information. Use null for fields where no information was found.

Format:
{{
  "relationship_to_user": "...",
  "professional_background": "...",
  "key_information": "...",
  "goals": "...",
  "interests": "...",
  "email": "...",
  "phone": "...",
  "profile_data": {{
    "topics": ["topic1", "topic2"],
    "recent_highlights": "...",
    "action_items": [
      {{"description": "...", "priority": "high/medium/low", "deadline": "date or null"}}
    ],
    "sentiment_summary": "overall tone of interactions (positive/neutral/negative)",
    "interaction_frequency": "how often we interact (daily/weekly/monthly/rarely)"
  }}
}}
"""
        return prompt

    def _parse_enrichment_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Claude's response and extract the JSON data."""
        import re

        # Try to extract JSON from the response
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group())
                return data
            except json.JSONDecodeError as e:
                print(f"Error parsing JSON: {e}")
                return {}

        return {}

    def _fallback_enrichment(
        self,
        person_name: str,
        interactions: List[str],
        current_profile: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Fallback enrichment when Claude is not available.
        Uses simple heuristics to extract basic information.
        """
        enriched = current_profile.copy() if current_profile else {}

        # Simple heuristic: count interactions and update last interaction
        enriched["profile_data"] = enriched.get("profile_data", {})
        enriched["profile_data"]["total_interactions"] = len(interactions)

        # Try to extract email addresses
        import re
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'

        for interaction in interactions:
            emails = re.findall(email_pattern, interaction)
            if emails and not enriched.get("email"):
                enriched["email"] = emails[0]

        return enriched

    async def analyze_sentiment(self, text: str) -> str:
        """
        Analyze the sentiment of an interaction.

        Returns: "positive", "neutral", or "negative"
        """
        if not self.claude_client:
            return "neutral"

        prompt = f"""Analyze the sentiment of the following text and respond with exactly one word: "positive", "neutral", or "negative".

Text:
{text}

Sentiment:"""

        try:
            completion = self.claude_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=10
            )

            sentiment = completion.choices[0].message.content.strip().lower()
            if sentiment in ["positive", "neutral", "negative"]:
                return sentiment
            return "neutral"

        except Exception as e:
            print(f"Error analyzing sentiment: {e}")
            return "neutral"

    async def extract_action_items(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract action items, commitments, or follow-ups from text.

        Returns: List of action items with description, priority, and deadline
        """
        if not self.claude_client:
            return []

        prompt = f"""Extract any action items, commitments, follow-ups, or TODOs from the following text.

For each action item, provide:
- description: What needs to be done
- priority: "high", "medium", or "low"
- deadline: Date if mentioned (ISO format), or null

Text:
{text}

Respond with a JSON array of action items. If there are no action items, respond with an empty array [].

Format:
[
  {{"description": "...", "priority": "...", "deadline": "2024-01-15" or null}}
]
"""

        try:
            completion = self.claude_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000
            )

            response_text = completion.choices[0].message.content

            # Try to extract JSON array
            import re
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                action_items = json.loads(json_match.group())
                return action_items

            return []

        except Exception as e:
            print(f"Error extracting action items: {e}")
            return []


# Singleton instance
_profile_enrichment_service = None

def get_profile_enrichment_service() -> ProfileEnrichmentService:
    """Get the singleton profile enrichment service instance."""
    global _profile_enrichment_service
    if _profile_enrichment_service is None:
        _profile_enrichment_service = ProfileEnrichmentService()
    return _profile_enrichment_service
