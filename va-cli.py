#!/usr/bin/env python3
"""
VA CLI - Command-line interface for Vulnerability Assessment
Navigate the application, manage checklists, and generate reports
"""

import click
import sys
import os
from pathlib import Path
from tabulate import tabulate
from datetime import datetime, timedelta

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from database import SessionLocal, init_db
from services import ChecklistService, VulnerabilityService, ReportService
from models import ChecklistStatus, ChecklistItemStatus, Priority, ReportType, ReportFormat
from report_generator import ReportGenerator

# Initialize database
init_db()

@click.group()
def cli():
    """VA - Vulnerability Assessment CLI Tool

    Navigate the application, manage checklists, and generate reports.
    """
    pass

# ============= CHECKLIST COMMANDS =============

@cli.group()
def checklist():
    """Manage security assessment checklists"""
    pass

@checklist.command("create")
@click.option("--name", prompt="Checklist name", help="Name of the checklist")
@click.option("--description", default="", help="Description")
@click.option("--category", default="", help="Category (e.g., OWASP, NIST, compliance)")
def checklist_create(name, description, category):
    """Create a new checklist"""
    db = SessionLocal()
    try:
        result = ChecklistService.create_checklist(db, name, description, category)
        click.echo(f"✓ Checklist created successfully!")
        click.echo(f"  ID: {result.id}")
        click.echo(f"  Name: {result.name}")
        click.echo(f"  Status: {result.status.value}")
    finally:
        db.close()

@checklist.command("list")
@click.option("--status", type=click.Choice(['draft', 'active', 'archived']), help="Filter by status")
def checklist_list(status):
    """List all checklists"""
    db = SessionLocal()
    try:
        status_enum = ChecklistStatus(status) if status else None
        checklists = ChecklistService.list_checklists(db, status_enum)

        if not checklists:
            click.echo("No checklists found.")
            return

        table_data = []
        for c in checklists:
            progress = ChecklistService.get_checklist_progress(db, c.id)
            table_data.append([
                c.id[:8],
                c.name,
                c.category or "N/A",
                c.status.value,
                f"{progress['percentage']}%",
                f"{progress['completed']}/{progress['total']}",
                c.created_at.strftime("%Y-%m-%d")
            ])

        headers = ["ID", "Name", "Category", "Status", "Progress", "Items", "Created"]
        click.echo(tabulate(table_data, headers=headers, tablefmt="grid"))
    finally:
        db.close()

@checklist.command("show")
@click.argument("checklist_id")
def checklist_show(checklist_id):
    """Show detailed checklist information"""
    db = SessionLocal()
    try:
        checklist = ChecklistService.get_checklist(db, checklist_id)
        if not checklist:
            click.echo(f"✗ Checklist not found: {checklist_id}", err=True)
            return

        click.echo(f"\n{'='*60}")
        click.echo(f"Checklist: {checklist.name}")
        click.echo(f"{'='*60}")
        click.echo(f"ID: {checklist.id}")
        click.echo(f"Description: {checklist.description or 'N/A'}")
        click.echo(f"Category: {checklist.category or 'N/A'}")
        click.echo(f"Status: {checklist.status.value}")
        click.echo(f"Created: {checklist.created_at}")

        progress = ChecklistService.get_checklist_progress(db, checklist_id)
        click.echo(f"\nProgress: {progress['percentage']}% ({progress['completed']}/{progress['total']} items)")

        if checklist.items:
            click.echo(f"\nItems:")
            table_data = []
            for item in checklist.items:
                table_data.append([
                    item.id[:8],
                    item.title[:40],
                    item.priority.value,
                    item.status.value,
                    item.assigned_to or "unassigned",
                    item.due_date.strftime("%Y-%m-%d") if item.due_date else "N/A"
                ])

            headers = ["ID", "Title", "Priority", "Status", "Assigned To", "Due Date"]
            click.echo(tabulate(table_data, headers=headers, tablefmt="grid"))
    finally:
        db.close()

@checklist.command("add-item")
@click.argument("checklist_id")
@click.option("--title", prompt="Item title", help="Title of the checklist item")
@click.option("--description", default="", help="Description")
@click.option("--priority", type=click.Choice(['critical', 'high', 'medium', 'low']), default='medium')
@click.option("--assigned-to", default="", help="Person assigned to this item")
@click.option("--due-days", type=int, help="Days until due (from today)")
def checklist_add_item(checklist_id, title, description, priority, assigned_to, due_days):
    """Add an item to a checklist"""
    db = SessionLocal()
    try:
        due_date = None
        if due_days:
            due_date = datetime.now() + timedelta(days=due_days)

        priority_enum = Priority(priority)
        result = ChecklistService.add_item(
            db, checklist_id, title, description, priority_enum, assigned_to, due_date
        )
        click.echo(f"✓ Item added successfully!")
        click.echo(f"  ID: {result.id}")
        click.echo(f"  Title: {result.title}")
        click.echo(f"  Priority: {result.priority.value}")
    finally:
        db.close()

@checklist.command("update-item")
@click.argument("item_id")
@click.option("--status", type=click.Choice(['pending', 'in_progress', 'completed', 'skipped']), required=True)
def checklist_update_item(item_id, status):
    """Update checklist item status"""
    db = SessionLocal()
    try:
        status_enum = ChecklistItemStatus(status)
        result = ChecklistService.update_item_status(db, item_id, status_enum)
        if result:
            click.echo(f"✓ Item status updated to: {result.status.value}")
            if result.completion_date:
                click.echo(f"  Completed: {result.completion_date}")
        else:
            click.echo(f"✗ Item not found: {item_id}", err=True)
    finally:
        db.close()

# ============= VULNERABILITY COMMANDS =============

@cli.group()
def vuln():
    """Manage vulnerabilities"""
    pass

@vuln.command("add")
@click.option("--title", prompt="Vulnerability title", help="Title/name of vulnerability")
@click.option("--description", default="", help="Detailed description")
@click.option("--severity", type=click.Choice(['critical', 'high', 'medium', 'low']), default='medium')
@click.option("--system", default="", help="Affected system")
@click.option("--cve", default="", help="CVE ID if applicable")
def vuln_add(title, description, severity, system, cve):
    """Add a new vulnerability"""
    db = SessionLocal()
    try:
        severity_enum = Priority(severity)
        result = VulnerabilityService.create_vulnerability(
            db, title, description, severity_enum, system, cve
        )
        click.echo(f"✓ Vulnerability added successfully!")
        click.echo(f"  ID: {result.id}")
        click.echo(f"  Title: {result.title}")
        click.echo(f"  Severity: {result.severity.value}")
    finally:
        db.close()

@vuln.command("list")
@click.option("--status", help="Filter by status (open, in_progress, resolved)")
@click.option("--severity", type=click.Choice(['critical', 'high', 'medium', 'low']), help="Filter by severity")
def vuln_list(status, severity):
    """List all vulnerabilities"""
    db = SessionLocal()
    try:
        severity_enum = Priority(severity) if severity else None
        vulns = VulnerabilityService.list_vulnerabilities(db, status, severity_enum)

        if not vulns:
            click.echo("No vulnerabilities found.")
            return

        table_data = []
        for v in vulns:
            table_data.append([
                v.id[:8],
                v.title[:40],
                v.severity.value,
                v.status,
                v.cve_id or "N/A",
                v.affected_system or "N/A",
                v.discovered_at.strftime("%Y-%m-%d")
            ])

        headers = ["ID", "Title", "Severity", "Status", "CVE", "System", "Discovered"]
        click.echo(tabulate(table_data, headers=headers, tablefmt="grid"))
    finally:
        db.close()

@vuln.command("stats")
def vuln_stats():
    """Show vulnerability statistics"""
    db = SessionLocal()
    try:
        stats = VulnerabilityService.get_vulnerability_stats(db)

        click.echo(f"\n{'='*50}")
        click.echo(f"Vulnerability Statistics")
        click.echo(f"{'='*50}")
        click.echo(f"Total Vulnerabilities: {stats['total']}")
        click.echo(f"\nBy Severity:")
        click.echo(f"  Critical: {stats['by_severity']['critical']}")
        click.echo(f"  High:     {stats['by_severity']['high']}")
        click.echo(f"  Medium:   {stats['by_severity']['medium']}")
        click.echo(f"  Low:      {stats['by_severity']['low']}")
        click.echo(f"\nBy Status:")
        click.echo(f"  Open:        {stats['by_status']['open']}")
        click.echo(f"  In Progress: {stats['by_status']['in_progress']}")
        click.echo(f"  Resolved:    {stats['by_status']['resolved']}")
        click.echo(f"\nAvg Resolution Time: {stats['avg_resolution_days']} days")
    finally:
        db.close()

# ============= REPORT COMMANDS =============

@cli.group()
def report():
    """Generate and manage reports"""
    pass

@report.command("generate")
@click.option("--name", prompt="Report name", help="Name of the report")
@click.option("--type", type=click.Choice(['summary', 'detailed', 'compliance', 'executive']), default='summary')
@click.option("--format", type=click.Choice(['html', 'json', 'csv']), default='html')
@click.option("--days", type=int, default=30, help="Number of days to include (from today)")
def report_generate(name, type, format, days):
    """Generate a new report"""
    db = SessionLocal()
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        type_enum = ReportType(type)
        format_enum = ReportFormat(format)

        result = ReportService.create_report(
            db, name, type_enum, format_enum, "cli", start_date, end_date
        )

        # Save report file
        filepath = ReportGenerator.save_report(result.metrics, name, format)
        result.file_path = filepath
        db.commit()

        click.echo(f"✓ Report generated successfully!")
        click.echo(f"  ID: {result.id}")
        click.echo(f"  Name: {result.name}")
        click.echo(f"  Type: {result.type.value}")
        click.echo(f"  Format: {result.format.value}")
        click.echo(f"  File: {filepath}")
    finally:
        db.close()

@report.command("list")
def report_list():
    """List all generated reports"""
    db = SessionLocal()
    try:
        reports = ReportService.list_reports(db)

        if not reports:
            click.echo("No reports found.")
            return

        table_data = []
        for r in reports:
            table_data.append([
                r.id[:8],
                r.name,
                r.type.value,
                r.format.value,
                r.generated_at.strftime("%Y-%m-%d %H:%M"),
                r.file_path or "N/A"
            ])

        headers = ["ID", "Name", "Type", "Format", "Generated", "File"]
        click.echo(tabulate(table_data, headers=headers, tablefmt="grid"))
    finally:
        db.close()

@report.command("dashboard")
def report_dashboard():
    """Show current dashboard metrics"""
    db = SessionLocal()
    try:
        metrics = ReportService.generate_metrics(db)

        click.echo(f"\n{'='*60}")
        click.echo(f"VA Dashboard - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        click.echo(f"{'='*60}")

        vuln_data = metrics.get("vulnerabilities", {})
        click.echo(f"\nVulnerabilities:")
        click.echo(f"  Total: {vuln_data.get('total', 0)}")
        click.echo(f"  Critical: {vuln_data.get('by_severity', {}).get('critical', 0)}")
        click.echo(f"  High: {vuln_data.get('by_severity', {}).get('high', 0)}")
        click.echo(f"  Medium: {vuln_data.get('by_severity', {}).get('medium', 0)}")
        click.echo(f"  Low: {vuln_data.get('by_severity', {}).get('low', 0)}")

        checklists = metrics.get("checklists", [])
        if checklists:
            click.echo(f"\nActive Checklists: {len(checklists)}")
            for checklist in checklists:
                progress = checklist.get("progress", {})
                click.echo(f"  • {checklist.get('name')}: {progress.get('percentage')}% complete")
    finally:
        db.close()

# ============= NAVIGATION COMMANDS =============

@cli.command("init")
def init():
    """Initialize the VA application with sample data"""
    db = SessionLocal()
    try:
        click.echo("Initializing VA application...")

        # Create sample checklist
        checklist = ChecklistService.create_checklist(
            db, "OWASP Top 10 Assessment", "Security audit based on OWASP Top 10", "OWASP"
        )
        click.echo(f"✓ Created sample checklist: {checklist.name}")

        # Add sample items
        items = [
            ("Check for SQL Injection vulnerabilities", "critical", "Review all database queries"),
            ("Verify authentication mechanisms", "high", "Test login, session management"),
            ("Review access control implementation", "high", "Check authorization logic"),
            ("Test for XSS vulnerabilities", "medium", "Review input validation and output encoding"),
        ]

        for title, priority, description in items:
            ChecklistService.add_item(
                db, checklist.id, title, description, Priority(priority)
            )
        click.echo(f"✓ Added {len(items)} checklist items")

        # Create sample vulnerabilities
        vulns = [
            ("SQL Injection in login form", "critical", "Authentication module", "CVE-2024-0001"),
            ("XSS in user profile", "high", "User management", ""),
            ("Weak password policy", "medium", "Authentication module", ""),
        ]

        for title, severity, system, cve in vulns:
            VulnerabilityService.create_vulnerability(
                db, title, "", Priority(severity), system, cve
            )
        click.echo(f"✓ Created {len(vulns)} sample vulnerabilities")

        click.echo("\n✓ Initialization complete!")
        click.echo("\nQuick start:")
        click.echo("  va-cli checklist list       # View checklists")
        click.echo("  va-cli vuln list            # View vulnerabilities")
        click.echo("  va-cli report dashboard     # View dashboard")
        click.echo("  va-cli report generate      # Generate a report")
    finally:
        db.close()

@cli.command("status")
def status():
    """Show application status and quick overview"""
    db = SessionLocal()
    try:
        checklists = ChecklistService.list_checklists(db, ChecklistStatus.ACTIVE)
        all_vulns = VulnerabilityService.list_vulnerabilities(db)
        open_vulns = VulnerabilityService.list_vulnerabilities(db, status="open")

        click.echo(f"\n{'='*50}")
        click.echo(f"VA Application Status")
        click.echo(f"{'='*50}")
        click.echo(f"Active Checklists: {len(checklists)}")
        click.echo(f"Total Vulnerabilities: {len(all_vulns)}")
        click.echo(f"Open Vulnerabilities: {len(open_vulns)}")
        click.echo(f"\nDatabase: SQLite (va_database.db)")
        click.echo(f"Reports Directory: ./reports/")
    finally:
        db.close()

if __name__ == "__main__":
    cli()
