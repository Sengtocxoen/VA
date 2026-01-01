from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text, Enum, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
import uuid

Base = declarative_base()

class ChecklistStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"

class ChecklistItemStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"

class Priority(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class ReportType(str, enum.Enum):
    SUMMARY = "summary"
    DETAILED = "detailed"
    COMPLIANCE = "compliance"
    EXECUTIVE = "executive"

class ReportFormat(str, enum.Enum):
    PDF = "pdf"
    HTML = "html"
    JSON = "json"
    CSV = "csv"

class Checklist(Base):
    __tablename__ = "checklists"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    description = Column(Text)
    category = Column(String)
    status = Column(Enum(ChecklistStatus), default=ChecklistStatus.DRAFT)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    items = relationship("ChecklistItem", back_populates="checklist", cascade="all, delete-orphan")

class ChecklistItem(Base):
    __tablename__ = "checklist_items"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    checklist_id = Column(String, ForeignKey("checklists.id"))
    title = Column(String, nullable=False)
    description = Column(Text)
    priority = Column(Enum(Priority), default=Priority.MEDIUM)
    status = Column(Enum(ChecklistItemStatus), default=ChecklistItemStatus.PENDING)
    assigned_to = Column(String)
    due_date = Column(DateTime)
    completion_date = Column(DateTime)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    checklist = relationship("Checklist", back_populates="items")

class Report(Base):
    __tablename__ = "reports"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    type = Column(Enum(ReportType), default=ReportType.SUMMARY)
    format = Column(Enum(ReportFormat), default=ReportFormat.HTML)
    generated_at = Column(DateTime, default=datetime.utcnow)
    generated_by = Column(String)
    date_range_start = Column(DateTime)
    date_range_end = Column(DateTime)
    filters = Column(JSON)
    metrics = Column(JSON)
    file_path = Column(String)

class Vulnerability(Base):
    __tablename__ = "vulnerabilities"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False)
    description = Column(Text)
    severity = Column(Enum(Priority), default=Priority.MEDIUM)
    status = Column(String, default="open")
    cve_id = Column(String)
    discovered_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)
    affected_system = Column(String)
    remediation_notes = Column(Text)
