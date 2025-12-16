from fastapi import APIRouter, UploadFile, File, Form
from typing import Optional
from services.pipeline_service import process_plumbing_plan

router = APIRouter(tags=["analysis"])

@router.post("/process")
async def analyze_plan(
    legend: UploadFile = File(...),
    flow_diagram: UploadFile = File(...),
    component_costs: Optional[str] = Form(None)   # ← NOT REQUIRED NOW
):
    return await process_plumbing_plan(
        legend,
        flow_diagram,
        component_costs
    )
