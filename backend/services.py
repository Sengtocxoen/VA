from sqlalchemy.orm import Session
from models import (
    Checklist, ChecklistItem, Report, Vulnerability,
    ChecklistStatus, ChecklistItemStatus, Priority, ReportType, ReportFormat
)
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import json

class ChecklistService:
    @staticmethod
    def create_checklist(db: Session, name: str, description: str = "", category: str = "") -> Checklist:
        checklist = Checklist(name=name, description=description, category=category)
        db.add(checklist)
        db.commit()
        db.refresh(checklist)
        return checklist

    @staticmethod
    def get_checklist(db: Session, checklist_id: str) -> Optional[Checklist]:
        return db.query(Checklist).filter(Checklist.id == checklist_id).first()

    @staticmethod
    def list_checklists(db: Session, status: Optional[ChecklistStatus] = None) -> List[Checklist]:
        query = db.query(Checklist)
        if status:
            query = query.filter(Checklist.status == status)
        return query.all()

    @staticmethod
    def add_item(db: Session, checklist_id: str, title: str, description: str = "",
                 priority: Priority = Priority.MEDIUM, assigned_to: str = "",
                 due_date: Optional[datetime] = None) -> ChecklistItem:
        item = ChecklistItem(
            checklist_id=checklist_id,
            title=title,
            description=description,
            priority=priority,
            assigned_to=assigned_to,
            due_date=due_date
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def update_item_status(db: Session, item_id: str, status: ChecklistItemStatus) -> Optional[ChecklistItem]:
        item = db.query(ChecklistItem).filter(ChecklistItem.id == item_id).first()
        if item:
            item.status = status
            if status == ChecklistItemStatus.COMPLETED:
                item.completion_date = datetime.utcnow()
            db.commit()
            db.refresh(item)
        return item

    @staticmethod
    def get_checklist_progress(db: Session, checklist_id: str) -> Dict[str, Any]:
        items = db.query(ChecklistItem).filter(ChecklistItem.checklist_id == checklist_id).all()
        total = len(items)
        if total == 0:
            return {"total": 0, "completed": 0, "in_progress": 0, "pending": 0, "percentage": 0}

        completed = sum(1 for item in items if item.status == ChecklistItemStatus.COMPLETED)
        in_progress = sum(1 for item in items if item.status == ChecklistItemStatus.IN_PROGRESS)
        pending = sum(1 for item in items if item.status == ChecklistItemStatus.PENDING)

        return {
            "total": total,
            "completed": completed,
            "in_progress": in_progress,
            "pending": pending,
            "percentage": round((completed / total) * 100, 2)
        }

class VulnerabilityService:
    @staticmethod
    def create_vulnerability(db: Session, title: str, description: str = "",
                           severity: Priority = Priority.MEDIUM, affected_system: str = "",
                           cve_id: str = "") -> Vulnerability:
        vuln = Vulnerability(
            title=title,
            description=description,
            severity=severity,
            affected_system=affected_system,
            cve_id=cve_id
        )
        db.add(vuln)
        db.commit()
        db.refresh(vuln)
        return vuln

    @staticmethod
    def list_vulnerabilities(db: Session, status: Optional[str] = None,
                            severity: Optional[Priority] = None) -> List[Vulnerability]:
        query = db.query(Vulnerability)
        if status:
            query = query.filter(Vulnerability.status == status)
        if severity:
            query = query.filter(Vulnerability.severity == severity)
        return query.all()

    @staticmethod
    def get_vulnerability_stats(db: Session) -> Dict[str, Any]:
        vulns = db.query(Vulnerability).all()
        total = len(vulns)

        by_severity = {
            "critical": sum(1 for v in vulns if v.severity == Priority.CRITICAL),
            "high": sum(1 for v in vulns if v.severity == Priority.HIGH),
            "medium": sum(1 for v in vulns if v.severity == Priority.MEDIUM),
            "low": sum(1 for v in vulns if v.severity == Priority.LOW),
        }

        by_status = {
            "open": sum(1 for v in vulns if v.status == "open"),
            "in_progress": sum(1 for v in vulns if v.status == "in_progress"),
            "resolved": sum(1 for v in vulns if v.status == "resolved"),
        }

        # Calculate average time to resolution
        resolved_vulns = [v for v in vulns if v.resolved_at and v.discovered_at]
        if resolved_vulns:
            avg_resolution_time = sum(
                (v.resolved_at - v.discovered_at).total_seconds()
                for v in resolved_vulns
            ) / len(resolved_vulns) / 86400  # Convert to days
        else:
            avg_resolution_time = 0

        return {
            "total": total,
            "by_severity": by_severity,
            "by_status": by_status,
            "avg_resolution_days": round(avg_resolution_time, 2)
        }

class ReportService:
    @staticmethod
    def generate_metrics(db: Session, start_date: Optional[datetime] = None,
                        end_date: Optional[datetime] = None) -> Dict[str, Any]:
        if not end_date:
            end_date = datetime.utcnow()
        if not start_date:
            start_date = end_date - timedelta(days=30)

        # Get vulnerability stats
        vuln_stats = VulnerabilityService.get_vulnerability_stats(db)

        # Get checklist progress
        checklists = ChecklistService.list_checklists(db, status=ChecklistStatus.ACTIVE)
        checklist_data = []
        for checklist in checklists:
            progress = ChecklistService.get_checklist_progress(db, checklist.id)
            checklist_data.append({
                "name": checklist.name,
                "category": checklist.category,
                "progress": progress
            })

        return {
            "report_period": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            },
            "vulnerabilities": vuln_stats,
            "checklists": checklist_data,
            "generated_at": datetime.utcnow().isoformat()
        }

    @staticmethod
    def create_report(db: Session, name: str, report_type: ReportType = ReportType.SUMMARY,
                     format: ReportFormat = ReportFormat.HTML, generated_by: str = "system",
                     start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> Report:
        metrics = ReportService.generate_metrics(db, start_date, end_date)

        report = Report(
            name=name,
            type=report_type,
            format=format,
            generated_by=generated_by,
            date_range_start=start_date,
            date_range_end=end_date,
            metrics=metrics
        )
        db.add(report)
        db.commit()
        db.refresh(report)
        return report

    @staticmethod
    def list_reports(db: Session) -> List[Report]:
        return db.query(Report).order_by(Report.generated_at.desc()).all()
