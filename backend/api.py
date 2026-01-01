from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from database import get_db, init_db
from services import ChecklistService, VulnerabilityService, ReportService
from models import ChecklistStatus, ChecklistItemStatus, Priority, ReportType, ReportFormat
from report_generator import ReportGenerator

app = FastAPI(title="VA - Vulnerability Assessment API", version="1.0.0")

# Pydantic models for API
class ChecklistCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    category: Optional[str] = ""

class ChecklistItemCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    priority: Optional[Priority] = Priority.MEDIUM
    assigned_to: Optional[str] = ""
    due_date: Optional[datetime] = None

class ChecklistItemStatusUpdate(BaseModel):
    status: ChecklistItemStatus

class VulnerabilityCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    severity: Optional[Priority] = Priority.MEDIUM
    affected_system: Optional[str] = ""
    cve_id: Optional[str] = ""

class ReportCreate(BaseModel):
    name: str
    type: Optional[ReportType] = ReportType.SUMMARY
    format: Optional[ReportFormat] = ReportFormat.HTML
    generated_by: Optional[str] = "api"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()

# Health check
@app.get("/")
def root():
    return {"message": "VA - Vulnerability Assessment API", "status": "running"}

# Checklist endpoints
@app.post("/api/v1/checklists")
def create_checklist(checklist: ChecklistCreate, db: Session = Depends(get_db)):
    result = ChecklistService.create_checklist(db, checklist.name, checklist.description, checklist.category)
    return {"id": result.id, "name": result.name, "status": result.status}

@app.get("/api/v1/checklists")
def list_checklists(status: Optional[ChecklistStatus] = None, db: Session = Depends(get_db)):
    checklists = ChecklistService.list_checklists(db, status)
    return [{"id": c.id, "name": c.name, "status": c.status, "category": c.category, "created_at": c.created_at}
            for c in checklists]

@app.get("/api/v1/checklists/{checklist_id}")
def get_checklist(checklist_id: str, db: Session = Depends(get_db)):
    checklist = ChecklistService.get_checklist(db, checklist_id)
    if not checklist:
        raise HTTPException(status_code=404, detail="Checklist not found")
    progress = ChecklistService.get_checklist_progress(db, checklist_id)
    return {
        "id": checklist.id,
        "name": checklist.name,
        "description": checklist.description,
        "category": checklist.category,
        "status": checklist.status,
        "created_at": checklist.created_at,
        "progress": progress,
        "items": [{
            "id": item.id,
            "title": item.title,
            "description": item.description,
            "priority": item.priority,
            "status": item.status,
            "assigned_to": item.assigned_to,
            "due_date": item.due_date,
            "completion_date": item.completion_date
        } for item in checklist.items]
    }

@app.post("/api/v1/checklists/{checklist_id}/items")
def add_checklist_item(checklist_id: str, item: ChecklistItemCreate, db: Session = Depends(get_db)):
    result = ChecklistService.add_item(
        db, checklist_id, item.title, item.description,
        item.priority, item.assigned_to, item.due_date
    )
    return {"id": result.id, "title": result.title, "status": result.status}

@app.patch("/api/v1/checklist-items/{item_id}")
def update_item_status(item_id: str, update: ChecklistItemStatusUpdate, db: Session = Depends(get_db)):
    result = ChecklistService.update_item_status(db, item_id, update.status)
    if not result:
        raise HTTPException(status_code=404, detail="Checklist item not found")
    return {"id": result.id, "status": result.status, "completion_date": result.completion_date}

# Vulnerability endpoints
@app.post("/api/v1/vulnerabilities")
def create_vulnerability(vuln: VulnerabilityCreate, db: Session = Depends(get_db)):
    result = VulnerabilityService.create_vulnerability(
        db, vuln.title, vuln.description, vuln.severity, vuln.affected_system, vuln.cve_id
    )
    return {"id": result.id, "title": result.title, "severity": result.severity}

@app.get("/api/v1/vulnerabilities")
def list_vulnerabilities(status: Optional[str] = None, severity: Optional[Priority] = None,
                        db: Session = Depends(get_db)):
    vulns = VulnerabilityService.list_vulnerabilities(db, status, severity)
    return [{
        "id": v.id,
        "title": v.title,
        "severity": v.severity,
        "status": v.status,
        "cve_id": v.cve_id,
        "discovered_at": v.discovered_at
    } for v in vulns]

@app.get("/api/v1/vulnerabilities/stats")
def get_vulnerability_stats(db: Session = Depends(get_db)):
    return VulnerabilityService.get_vulnerability_stats(db)

# Report endpoints
@app.post("/api/v1/reports/generate")
def generate_report(report: ReportCreate, db: Session = Depends(get_db)):
    result = ReportService.create_report(
        db, report.name, report.type, report.format,
        report.generated_by, report.start_date, report.end_date
    )

    # Save report file
    try:
        filepath = ReportGenerator.save_report(
            result.metrics, report.name, report.format.value
        )
        # Update report with file path
        result.file_path = filepath
        db.commit()

        return {
            "id": result.id,
            "name": result.name,
            "type": result.type,
            "format": result.format,
            "file_path": filepath,
            "generated_at": result.generated_at
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {str(e)}")

@app.get("/api/v1/reports")
def list_reports(db: Session = Depends(get_db)):
    reports = ReportService.list_reports(db)
    return [{
        "id": r.id,
        "name": r.name,
        "type": r.type,
        "format": r.format,
        "generated_at": r.generated_at,
        "file_path": r.file_path
    } for r in reports]

@app.get("/api/v1/metrics/dashboard")
def get_dashboard_metrics(db: Session = Depends(get_db)):
    return ReportService.generate_metrics(db)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
