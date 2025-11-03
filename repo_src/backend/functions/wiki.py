from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional

from repo_src.backend.database.connection import get_db
from repo_src.backend.pipelines.wiki_generation import WikiGenerationPipeline
from repo_src.backend.data.schemas import WikiGenerationRequest, WikiGenerationResponse

router = APIRouter(
    prefix="/api/wiki",
    tags=["wiki"],
    responses={404: {"description": "Not found"}},
)


@router.post("/generate/{person_id}")
def generate_person_wiki(
    person_id: int,
    output_dir: Optional[str] = Query("./wiki_output", description="Directory for wiki files"),
    db: Session = Depends(get_db)
):
    """
    Generate a wiki page for a specific person.

    Creates a Markdown file containing all profile information, relationships,
    and recent interactions for the specified person.
    """
    try:
        pipeline = WikiGenerationPipeline(output_dir=output_dir)
        filepath = pipeline.generate_person_wiki(person_id, db)

        return {
            "message": f"Successfully generated wiki for person {person_id}",
            "person_id": person_id,
            "filepath": filepath,
            "output_dir": output_dir
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate wiki: {str(e)}"
        )


@router.post("/generate/all", response_model=WikiGenerationResponse)
def generate_all_wikis(
    output_dir: Optional[str] = Query("./wiki_output", description="Directory for wiki files"),
    db: Session = Depends(get_db)
):
    """
    Generate wiki pages for all people in the database.

    Creates a complete set of Markdown files, one for each person, plus an index page
    that lists all people grouped by relationship type.
    """
    try:
        pipeline = WikiGenerationPipeline(output_dir=output_dir)
        result = pipeline.generate_all_wikis(db)

        return WikiGenerationResponse(
            message=f"Successfully generated {result['files_generated']} wiki files",
            files_generated=result["files_generated"],
            output_path=result["output_dir"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate wikis: {str(e)}"
        )
