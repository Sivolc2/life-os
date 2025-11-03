from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from repo_src.backend.database.connection import get_db
from repo_src.backend.pipelines.profile_enrichment import ProfileEnrichmentPipeline
from repo_src.backend.data.schemas import ProfileEnrichmentRequest, ProfileEnrichmentResponse

router = APIRouter(
    prefix="/api/enrichment",
    tags=["enrichment"],
    responses={404: {"description": "Not found"}},
)


@router.post("/{person_id}", response_model=ProfileEnrichmentResponse)
def enrich_person_profile(person_id: int, db: Session = Depends(get_db)):
    """
    Enrich a person's profile using Claude AI to analyze their interactions.

    This endpoint analyzes all interactions associated with a person and extracts
    structured profile information such as relationship type, professional background,
    goals, and interests.
    """
    try:
        pipeline = ProfileEnrichmentPipeline()
        result = pipeline.enrich_person_profile(person_id, db)

        return ProfileEnrichmentResponse(
            message=f"Successfully enriched profile for person {person_id}",
            person_id=person_id,
            fields_updated=result["fields_updated"]
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to enrich profile: {str(e)}"
        )


@router.post("/batch")
def enrich_all_profiles(
    min_interactions: int = 1,
    db: Session = Depends(get_db)
):
    """
    Enrich all person profiles that have sufficient interaction data.

    This endpoint processes all people in the database and enriches their profiles
    using Claude AI analysis.
    """
    try:
        pipeline = ProfileEnrichmentPipeline()
        result = pipeline.enrich_all_profiles(db, min_interactions=min_interactions)

        return {
            "message": f"Batch enrichment completed. Enriched {result['enriched']} profiles, skipped {result['skipped']}, failed {result['failed']}",
            "total_people": result["total_people"],
            "enriched": result["enriched"],
            "skipped": result["skipped"],
            "failed": result["failed"],
            "details": result["details"]
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to enrich profiles: {str(e)}"
        )
