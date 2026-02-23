from fastapi import APIRouter, HTTPException, UploadFile, File, BackgroundTasks
from api.schemas import HumanizeRequest, HumanizeResponse, IngestionResponse
from services.orchestrator.orchestrator import orchestrator_service
from services.ingestion import ingestion_service
from infrastructure.logging import logger
import shutil
import os

router = APIRouter()

@router.post("/humanize", response_model=HumanizeResponse)
async def humanize_text(request: HumanizeRequest):
    try:
        logger.info(f"Received humanize request. Text length: {len(request.text)}")
        result = await orchestrator_service.humanize(request.text)
        return HumanizeResponse(**result)
    except Exception as e:
        logger.error(f"Error processing request: {e}")
        # Return 500 but log details.
        # In prod, be careful not to expose sensitive error info.
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ingest", response_model=IngestionResponse)
async def ingest_dataset(file: UploadFile = File(...)):
    """
    Uploads a CSV dataset and triggers ingestion.
    The file is saved temporarily/permanently to 'data/' and then processed.
    """
    try:
        logger.info(f"Received ingestion request: {file.filename}")
        
        # Ensure data dir exists
        os.makedirs("data", exist_ok=True)
        file_path = f"data/{file.filename}"
        
        # Save uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Trigger Ingestion
        # Note: For large files, this should be a background task. 
        # For simplicity/demonstration of <50 items, we await it here.
        # If user wants async processing, we can use BackgroundTasks (fastapi)
        
        result = await ingestion_service.ingest_csv(file_path, limit=50)
        
        return IngestionResponse(**result)
        
    except Exception as e:
        logger.error(f"Error during ingestion API call: {e}")
        raise HTTPException(status_code=500, detail=str(e))
