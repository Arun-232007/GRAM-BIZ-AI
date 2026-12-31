from typing import List
from fastapi import APIRouter, HTTPException, Query

from app.database import database
from app.models.request_models import BusinessRequest
from app.models.response_models import AssessmentResponse, AssessmentSummary
from app.services.report_service import build_full_assessment

router = APIRouter()


@router.post(
    "/",
    response_model=AssessmentResponse,
    summary="Full Assessment",
    description="Generates financial structuring (with EMI), market analysis, "
                "risk analysis, SWOT and an overall feasibility decision, and "
                "persists the assessment to the database.",
)
def full_assessment(data: BusinessRequest):
    result = build_full_assessment(data)
    assessment_id, created_at = database.save_assessment(
        data.model_dump(),
        result,
    )
    result["id"] = assessment_id
    result["created_at"] = created_at
    return result


@router.get(
    "/",
    response_model=List[AssessmentSummary],
    summary="List Saved Assessments",
    description="Returns recent saved assessment summaries ordered newest first.",
)
def list_saved_assessments(limit: int = Query(default=20, ge=1, le=100)):
    return database.list_assessments(limit=limit)


@router.get(
    "/{assessment_id}",
    response_model=AssessmentResponse,
    summary="Get Saved Assessment",
    description="Retrieves a single persisted assessment by its ID.",
)
def get_saved_assessment(assessment_id: str):
    record = database.get_assessment(assessment_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Assessment not found.")
    return record


@router.delete(
    "/{assessment_id}",
    summary="Delete Saved Assessment",
    description="Deletes a persisted assessment by its ID.",
)
def delete_saved_assessment(assessment_id: str):
    deleted = database.delete_assessment(assessment_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Assessment not found.")
    return {"deleted": True, "id": assessment_id}
