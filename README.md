# DocTransform Engine

A production-grade academic research paper transformation system with a modern web interface and robust FastAPI backend.

## Overview

DocTransform Engine is a specialized document processing tool designed to transform academic research papers according to strict content preservation rules. The system removes images, converts tables to paragraphs, and translates equations to natural language while preserving all other content exactly as it appears.

## Features

### Document Transformations

1. **Image Handling**
   - Detects and removes all images, figures, diagrams, and charts
   - Leaves blank spaces where images appeared
   - Preserves figure numbers and references

2. **Table Conversion**
   - Converts tables to structured, meaningful paragraphs
   - Preserves all data, units, symbols, and numerical values
   - Maintains logical relationships from the original table

3. **Equation Processing**
   - Converts mathematical equations to natural language
   - Preserves all variables, symbols, and relationships
   - Handles LaTeX and Unicode mathematical notation

4. **Content Preservation**
   - Maintains all headings, subheadings, and citations
   - Preserves paragraph order and document structure
   - Keeps references and footnotes unchanged

### Technical Features

- **Modern Frontend**: Brutalist-scientific design with smooth animations
- **RESTful API**: FastAPI backend with comprehensive endpoints
- **File Processing**: PyMuPDF for PDF extraction and ReportLab for generation
- **Real-time Feedback**: Progress tracking and status updates
- **Error Handling**: Comprehensive validation and error reporting

## Project Structure

```
document-transformer/
├── frontend/
│   ├── index.html              # Main HTML interface
│   ├── css/
│   │   └── styles.css          # Brutalist-scientific styling
│   └── js/
│       └── app.js              # Frontend logic and API integration
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   ├── app/
│   │   ├── __init__.py
│   │   ├── pdf_processor.py   # PDF extraction logic
│   │   └── document_transformer.py  # Transformation engine
│   ├── uploads/                # Temporary upload directory
│   └── outputs/                # Transformed document storage
└── README.md                   # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Frontend Setup

The frontend is pure HTML/CSS/JavaScript and requires no build step. Simply open `index.html` in a browser after starting the backend server.

## Usage

### Starting the Backend Server

1. Navigate to the backend directory:
```bash
cd backend
```

2. Run the FastAPI server:
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### Using the Web Interface

1. Open `frontend/index.html` in a web browser
   
   Or use a simple HTTP server:
   ```bash
   cd frontend
   python -m http.server 3000
   ```
   Then navigate to `http://localhost:3000`

2. Upload a PDF document:
   - Click "Select File" or drag and drop a PDF
   - Only PDF files up to 50MB are accepted

3. Review transformation rules:
   - All transformations are displayed before processing
   - All rules are active by default

4. Process the document:
   - Click "Begin Transformation"
   - Monitor progress in real-time

5. Download the result:
   - Click "Download Transformed Document"
   - The transformed PDF maintains the original filename with "transformed_" prefix

## API Documentation

### Endpoints

#### `GET /`
Health check endpoint.

**Response:**
```json
{
  "service": "DocTransform Engine API",
  "status": "operational",
  "version": "1.0.0"
}
```

#### `POST /transform`
Transform an academic research paper.

**Request:**
- Content-Type: `multipart/form-data`
- Body: PDF file

**Response:**
```json
{
  "document_id": "uuid-string",
  "status": "completed",
  "stats": {
    "images_removed": 5,
    "tables_converted": 3,
    "equations_processed": 12,
    "content_preserved": true
  },
  "timestamp": "2026-01-28T10:30:00"
}
```

#### `GET /download/{document_id}`
Download a transformed document.

**Parameters:**
- `document_id`: UUID of the transformed document

**Response:**
- Content-Type: `application/pdf`
- File download

#### `GET /status/{document_id}`
Get transformation status and statistics.

**Parameters:**
- `document_id`: UUID of the document

**Response:**
```json
{
  "original_filename": "research_paper.pdf",
  "output_path": "outputs/uuid_transformed.pdf",
  "stats": {
    "images_removed": 5,
    "tables_converted": 3,
    "equations_processed": 12,
    "content_preserved": true
  },
  "timestamp": "2026-01-28T10:30:00"
}
```

#### `DELETE /cleanup/{document_id}`
Delete uploaded and transformed documents.

**Parameters:**
- `document_id`: UUID of the document

**Response:**
```json
{
  "status": "deleted",
  "document_id": "uuid-string"
}
```

## Configuration

### Backend Configuration

Edit `backend/main.py` to modify:

- **CORS Origins**: Update `allow_origins` in CORS middleware for production
- **Upload Limits**: Modify file size validation in `/transform` endpoint
- **Storage Paths**: Change `UPLOAD_DIR` and `OUTPUT_DIR` variables

### Frontend Configuration

Edit `frontend/js/app.js` to modify:

- **API URL**: Update `API_BASE_URL` constant
- **File Size Limit**: Modify `maxSize` in `handleFile()` function
- **Processing Stages**: Customize `stages` array in `processDocument()`

## Development

### Running in Development Mode

Backend with auto-reload:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Frontend with live server:
```bash
cd frontend
python -m http.server 3000
```

### API Documentation

FastAPI automatically generates interactive API documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Testing

### Manual Testing

1. Use the web interface to upload sample academic papers
2. Verify transformations are applied correctly
3. Check that original content is preserved
4. Download and review the transformed PDF

### API Testing

Use curl or tools like Postman:

```bash
# Upload and transform
curl -X POST "http://localhost:8000/transform" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@research_paper.pdf"

# Download result
curl -X GET "http://localhost:8000/download/{document_id}" \
  -H "accept: application/pdf" \
  --output transformed.pdf
```

## Limitations

1. **Table Detection**: Uses heuristic-based detection; complex tables may not be detected perfectly
2. **Equation Parsing**: Supports common LaTeX and Unicode; highly complex equations may need manual review
3. **Image Detection**: Relies on PDF metadata; embedded inline graphics may be handled differently
4. **File Size**: Maximum 50MB per document
5. **Format Support**: PDF only (no Word, LaTeX source, etc.)

## Future Enhancements

- [ ] Support for LaTeX source files
- [ ] Advanced table detection using ML models
- [ ] Equation parsing with SymPy integration
- [ ] Batch processing multiple documents
- [ ] User authentication and document history
- [ ] Cloud storage integration (S3, Google Drive)
- [ ] Docker containerization
- [ ] Automated testing suite

## Troubleshooting

### Backend Issues

**Port already in use:**
```bash
# Use a different port
uvicorn main:app --port 8001
```

**Module not found:**
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

### Frontend Issues

**CORS errors:**
- Check that backend is running on expected port
- Verify CORS middleware configuration in `main.py`

**Upload fails:**
- Check file size (max 50MB)
- Verify file is a valid PDF
- Check backend logs for errors

## License

This project is provided as-is for academic and research purposes.

## Support

For issues, questions, or contributions, please refer to the project repository.

---

Built with FastAPI, PyMuPDF, ReportLab, and modern web technologies.