from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import os
import uuid
from pathlib import Path
import shutil
from datetime import datetime
import traceback

from app.pdf_processor import PDFProcessor
from app.document_transformer import DocumentTransformer

app = FastAPI(
    title="DocTransform Engine API",
    description="Academic research paper transformation pipeline",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directories
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# In-memory storage for transformation results
transformations = {}


class TransformationResponse(BaseModel):
    document_id: str
    status: str
    stats: dict
    timestamp: str


class TransformationStats(BaseModel):
    images_removed: int
    tables_converted: int
    equations_processed: int
    content_preserved: bool


@app.get("/")
async def root():
    """API health check"""
    return {
        "service": "DocTransform Engine API",
        "status": "operational",
        "version": "1.0.0"
    }


@app.post("/transform", response_model=TransformationResponse)
async def transform_document(file: UploadFile = File(...)):
    """
    Transform an academic research paper PDF.
    
    Applies the following transformations:
    - Removes all images, figures, diagrams, and charts
    - Converts tables to structured paragraphs
    - Converts equations to natural language
    - Preserves all other content exactly
    """
    
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only PDF files are accepted."
        )
    
    # Generate unique document ID
    doc_id = str(uuid.uuid4())
    
    try:
        # Save uploaded file
        upload_path = UPLOAD_DIR / f"{doc_id}.pdf"
        with upload_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process PDF
        processor = PDFProcessor(upload_path)
        extracted_data = processor.extract()
        
        # Transform document
        transformer = DocumentTransformer()
        transformed_content = transformer.transform(extracted_data)
        
        # Generate output PDF
        output_path = OUTPUT_DIR / f"{doc_id}_transformed.pdf"
        transformer.generate_pdf(transformed_content, output_path)
        
        # Calculate statistics
        stats = TransformationStats(
            images_removed=extracted_data.get('images_count', 0),
            tables_converted=extracted_data.get('tables_count', 0),
            equations_processed=extracted_data.get('equations_count', 0),
            content_preserved=True
        )
        
        # Store transformation result
        transformations[doc_id] = {
            'original_filename': file.filename,
            'output_path': output_path,
            'stats': stats.dict(),
            'timestamp': datetime.now().isoformat()
        }
        
        return TransformationResponse(
            document_id=doc_id,
            status="completed",
            stats=stats.dict(),
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        # Print detailed error for debugging
        print(f"Error during transformation: {str(e)}")
        print(traceback.format_exc())
        
        # Cleanup on error
        if upload_path.exists():
            upload_path.unlink()
        
        raise HTTPException(
            status_code=500,
            detail=f"Transformation failed: {str(e)}"
        )


@app.get("/download/{document_id}")
async def download_document(document_id: str):
    """Download a transformed document"""
    
    if document_id not in transformations:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )
    
    transformation = transformations[document_id]
    output_path = transformation['output_path']
    
    if not output_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Transformed document file not found"
        )
    
    return FileResponse(
        path=output_path,
        media_type="application/pdf",
        filename=f"transformed_{transformation['original_filename']}"
    )


@app.get("/status/{document_id}")
async def get_status(document_id: str):
    """Get transformation status and statistics"""
    
    if document_id not in transformations:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )
    
    return transformations[document_id]


@app.delete("/cleanup/{document_id}")
async def cleanup_document(document_id: str):
    """Delete uploaded and transformed documents"""
    
    if document_id not in transformations:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )
    
    # Remove files
    upload_path = UPLOAD_DIR / f"{document_id}.pdf"
    if upload_path.exists():
        upload_path.unlink()
    
    output_path = transformations[document_id]['output_path']
    if output_path.exists():
        output_path.unlink()
    
    # Remove from storage
    del transformations[document_id]
    
    return {"status": "deleted", "document_id": document_id}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)