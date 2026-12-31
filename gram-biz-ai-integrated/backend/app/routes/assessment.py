from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query

from app.database import database
from app.models.request_models import BusinessRequest
from app.models.response_models import (
    AssessmentResponse,
    AssessmentStatsResponse,
    AssessmentSummary,
)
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
    description="Returns recent saved assessment summaries ordered newest first, "
                "with optional category filter and pagination.",
)
def list_saved_assessments(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    business_category: Optional[str] = Query(default=None),
):
    return database.list_assessments(
        limit=limit,
        offset=offset,
        business_category=business_category,
    )


@router.get(
    "/stats",
    response_model=AssessmentStatsResponse,
    summary="Assessment Analytics Summary",
    description="Returns aggregate counts, average feasibility score, and "
                "breakdowns by decision and business category.",
)
def assessment_stats():
    return database.get_assessment_stats()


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
