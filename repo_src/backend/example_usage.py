"""
Example Usage Script for LifeOS Backend

This script demonstrates how to use the LifeOS backend programmatically.
Run this after starting the backend server.
"""

import requests
import json
from datetime import datetime

# Base URL for the API
BASE_URL = "http://localhost:8000/api/social-graph"


def ingest_sample_text():
    """Ingest sample text with multiple people."""
    print("\n=== Ingesting Sample Text ===")

    sample_text = """
    Yesterday, I had lunch with Sarah Chen, who works as a product manager at TechStart Inc.
    She's been working on their new mobile app and mentioned that her colleague Mike Rodriguez,
    the lead engineer, has been doing amazing work on the backend architecture.

    Sarah mentioned she's passionate about user experience design and wants to learn more about
    AI integration. She also said Mike is interested in attending the upcoming tech conference
    in San Francisco.

    Later, I met with Dr. Emily Watson from Stanford University. She's a professor in the
    Computer Science department and is leading a research project on natural language processing.
    Emily is looking for industry partners for her research and asked if we'd be interested
    in collaborating. Her email is emily.watson@stanford.edu.
    """

    response = requests.post(
        f"{BASE_URL}/ingest",
        json={
            "text": sample_text,
            "source_type": "note",
            "source_id": "daily-notes-2024-01-15",
            "interaction_date": datetime.now().isoformat()
        }
    )

    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    return response.json()


def list_all_people():
    """List all people in the social graph."""
    print("\n=== Listing All People ===")

    response = requests.get(f"{BASE_URL}/people")

    print(f"Status: {response.status_code}")
    people = response.json()

    for person in people:
        print(f"\nID: {person['id']}")
        print(f"Name: {person['name']}")
        print(f"Relationship: {person.get('relationship_to_user', 'Unknown')}")
        print(f"Professional Background: {person.get('professional_background', 'N/A')}")

    return people


def get_person_details(person_id):
    """Get detailed information about a specific person."""
    print(f"\n=== Getting Details for Person {person_id} ===")

    response = requests.get(f"{BASE_URL}/people/{person_id}")

    if response.status_code == 200:
        person = response.json()
        print(json.dumps(person, indent=2, default=str))
        return person
    else:
        print(f"Error: {response.status_code}")
        return None


def enrich_profile(person_id):
    """Enrich a person's profile using Claude AI."""
    print(f"\n=== Enriching Profile for Person {person_id} ===")

    response = requests.post(f"{BASE_URL}/people/{person_id}/enrich")

    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(json.dumps(result, indent=2))
        return result
    else:
        print(f"Error: {response.text}")
        return None


def get_interactions(person_id):
    """Get all interactions for a person."""
    print(f"\n=== Getting Interactions for Person {person_id} ===")

    response = requests.get(f"{BASE_URL}/people/{person_id}/interactions")

    if response.status_code == 200:
        interactions = response.json()
        print(f"Found {len(interactions)} interactions")

        for i, interaction in enumerate(interactions, 1):
            print(f"\nInteraction {i}:")
            print(f"  Date: {interaction.get('interaction_date', 'N/A')}")
            print(f"  Source: {interaction.get('source_type', 'N/A')}")
            print(f"  Content: {interaction['content'][:100]}...")

        return interactions
    else:
        print(f"Error: {response.status_code}")
        return []


def create_relationship(person1_id, person2_id, rel_type="colleague"):
    """Create a relationship between two people."""
    print(f"\n=== Creating Relationship ===")

    response = requests.post(
        f"{BASE_URL}/relationships",
        json={
            "person_id": person1_id,
            "related_person_id": person2_id,
            "relationship_type": rel_type,
            "description": f"{rel_type} relationship",
            "strength": 7
        }
    )

    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(json.dumps(response.json(), indent=2, default=str))
        return response.json()
    else:
        print(f"Error: {response.text}")
        return None


def generate_wiki():
    """Generate wiki pages for all people."""
    print("\n=== Generating Wiki Pages ===")

    response = requests.post(
        f"{BASE_URL}/wiki/generate",
        json={}
    )

    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(json.dumps(result, indent=2))
        print(f"\nWiki files generated at: {result['output_path']}")
        return result
    else:
        print(f"Error: {response.text}")
        return None


def get_stats():
    """Get statistics about the social graph."""
    print("\n=== Social Graph Statistics ===")

    response = requests.get(f"{BASE_URL}/stats")

    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        stats = response.json()
        print(f"\nTotal People: {stats['total_people']}")
        print(f"Total Interactions: {stats['total_interactions']}")
        print(f"Total Relationships: {stats['total_relationships']}")
        print(f"Avg Interactions per Person: {stats['avg_interactions_per_person']:.2f}")
        return stats
    else:
        print(f"Error: {response.status_code}")
        return None


def main():
    """Run the complete example workflow."""
    print("=" * 60)
    print("LifeOS Backend - Example Usage")
    print("=" * 60)

    try:
        # 1. Ingest text
        ingest_result = ingest_sample_text()

        # 2. List all people
        people = list_all_people()

        if not people:
            print("\nNo people found. Ingestion may have failed.")
            return

        # 3. Get details for first person
        first_person_id = people[0]['id']
        get_person_details(first_person_id)

        # 4. Get interactions for first person
        get_interactions(first_person_id)

        # 5. Enrich profile (requires ANTHROPIC_API_KEY)
        print("\n⚠️  Profile enrichment requires ANTHROPIC_API_KEY in your .env file")
        user_input = input("Do you want to enrich profiles? (y/n): ")
        if user_input.lower() == 'y':
            for person in people[:3]:  # Enrich first 3 people
                enrich_profile(person['id'])

        # 6. Create relationships if multiple people exist
        if len(people) >= 2:
            create_relationship(people[0]['id'], people[1]['id'], "colleague")

        # 7. Generate wiki pages
        user_input = input("\nDo you want to generate wiki pages? (y/n): ")
        if user_input.lower() == 'y':
            generate_wiki()

        # 8. Get statistics
        get_stats()

        print("\n" + "=" * 60)
        print("Example workflow completed successfully!")
        print("=" * 60)

    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to the backend server.")
        print("Make sure the server is running at http://localhost:8000")
        print("\nTo start the server:")
        print("  cd repo_src/backend")
        print("  npm run dev")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
