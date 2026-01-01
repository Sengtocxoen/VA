# VA - Vulnerability Assessment Tools
## Usage Guide

This guide will help you navigate the VA application, create checklists, and generate reports for vulnerability management.

---

## Table of Contents

1. [Installation](#installation)
2. [Quick Start](#quick-start)
3. [Managing Checklists](#managing-checklists)
4. [Managing Vulnerabilities](#managing-vulnerabilities)
5. [Generating Reports](#generating-reports)
6. [Using the API](#using-the-api)
7. [Workflow Examples](#workflow-examples)

---

## Installation

### Prerequisites
- Python 3.8+
- pip

### Setup

```bash
# Run the setup script
chmod +x setup.sh
./setup.sh

# Activate the virtual environment
source venv/bin/activate
```

---

## Quick Start

### Initialize with Sample Data

```bash
./va-cli.py init
```

This creates sample checklists and vulnerabilities to get you started.

### Check Application Status

```bash
./va-cli.py status
```

Shows overview of active checklists, vulnerabilities, and system status.

### View Dashboard

```bash
./va-cli.py report dashboard
```

Displays real-time metrics and progress.

---

## Managing Checklists

Checklists help you organize security assessments, compliance checks, and vulnerability remediation tasks.

### Create a New Checklist

```bash
./va-cli.py checklist create \
  --name "NIST Cybersecurity Framework Assessment" \
  --description "Complete NIST CSF evaluation" \
  --category "NIST"
```

Or use interactive mode:
```bash
./va-cli.py checklist create
```

### List All Checklists

```bash
# List all checklists
./va-cli.py checklist list

# Filter by status
./va-cli.py checklist list --status active
./va-cli.py checklist list --status draft
```

### View Checklist Details

```bash
./va-cli.py checklist show <checklist-id>
```

Shows detailed information including all items, progress, and status.

### Add Items to Checklist

```bash
./va-cli.py checklist add-item <checklist-id> \
  --title "Verify firewall configuration" \
  --description "Check all firewall rules and policies" \
  --priority high \
  --assigned-to "security-team" \
  --due-days 7
```

Priority levels: `critical`, `high`, `medium`, `low`

### Update Item Status

```bash
# Mark item as in progress
./va-cli.py checklist update-item <item-id> --status in_progress

# Mark item as completed
./va-cli.py checklist update-item <item-id> --status completed

# Skip an item
./va-cli.py checklist update-item <item-id> --status skipped
```

Status options: `pending`, `in_progress`, `completed`, `skipped`

---

## Managing Vulnerabilities

Track discovered vulnerabilities from the initial discovery through remediation.

### Add a Vulnerability

```bash
./va-cli.py vuln add \
  --title "SQL Injection in user registration" \
  --description "Unvalidated input in signup form allows SQL injection" \
  --severity critical \
  --system "Web Application - Auth Module" \
  --cve CVE-2024-12345
```

Or use interactive mode:
```bash
./va-cli.py vuln add
```

### List Vulnerabilities

```bash
# List all vulnerabilities
./va-cli.py vuln list

# Filter by status
./va-cli.py vuln list --status open
./va-cli.py vuln list --status in_progress

# Filter by severity
./va-cli.py vuln list --severity critical
./va-cli.py vuln list --severity high
```

### View Vulnerability Statistics

```bash
./va-cli.py vuln stats
```

Shows:
- Total vulnerabilities
- Breakdown by severity
- Breakdown by status
- Average resolution time

---

## Generating Reports

Generate comprehensive reports for stakeholders, compliance, and tracking.

### Generate a Report

```bash
# Generate HTML report for last 30 days
./va-cli.py report generate \
  --name "Monthly Security Report" \
  --type summary \
  --format html \
  --days 30

# Generate detailed JSON report
./va-cli.py report generate \
  --name "Q1 Security Assessment" \
  --type detailed \
  --format json \
  --days 90

# Generate CSV for data analysis
./va-cli.py report generate \
  --name "Vulnerability Data Export" \
  --type summary \
  --format csv \
  --days 60
```

**Report Types:**
- `summary` - High-level overview with key metrics
- `detailed` - Comprehensive report with all data
- `compliance` - Focused on compliance requirements
- `executive` - Executive summary for leadership

**Formats:**
- `html` - Rich, styled HTML with charts (recommended)
- `json` - Structured data for integration
- `csv` - Tabular data for spreadsheets

### List Generated Reports

```bash
./va-cli.py report list
```

Shows all previously generated reports with file paths.

### View Current Dashboard

```bash
./va-cli.py report dashboard
```

Real-time view of current metrics without generating a file.

---

## Using the API

### Start the API Server

```bash
python backend/api.py
```

API will be available at `http://localhost:8000`

### API Documentation

Once the server is running, visit:
- **Interactive Docs**: http://localhost:8000/docs
- **API Schema**: http://localhost:8000/openapi.json

### Example API Calls

```bash
# Get all checklists
curl http://localhost:8000/api/v1/checklists

# Create a checklist
curl -X POST http://localhost:8000/api/v1/checklists \
  -H "Content-Type: application/json" \
  -d '{"name": "Security Audit", "category": "compliance"}'

# Get vulnerability stats
curl http://localhost:8000/api/v1/vulnerabilities/stats

# Generate a report
curl -X POST http://localhost:8000/api/v1/reports/generate \
  -H "Content-Type: application/json" \
  -d '{"name": "API Report", "type": "summary", "format": "json"}'
```

---

## Workflow Examples

### Example 1: Security Audit Workflow

```bash
# 1. Create an audit checklist
./va-cli.py checklist create \
  --name "Q1 2024 Security Audit" \
  --category "Internal Audit"

# 2. Add audit tasks
./va-cli.py checklist add-item <checklist-id> \
  --title "Review user access controls" \
  --priority high \
  --due-days 5

# 3. As you work, update progress
./va-cli.py checklist update-item <item-id> --status in_progress
./va-cli.py checklist update-item <item-id> --status completed

# 4. Track discovered vulnerabilities
./va-cli.py vuln add \
  --title "Weak password policy detected" \
  --severity medium \
  --system "Authentication"

# 5. Check progress
./va-cli.py checklist show <checklist-id>

# 6. Generate final report
./va-cli.py report generate \
  --name "Q1 Audit Report" \
  --type detailed \
  --format html
```

### Example 2: Vulnerability Management

```bash
# 1. Log vulnerabilities as discovered
./va-cli.py vuln add --title "XSS in comments" --severity high
./va-cli.py vuln add --title "Outdated library" --severity low

# 2. View current state
./va-cli.py vuln list --status open

# 3. Check statistics
./va-cli.py vuln stats

# 4. Generate weekly report
./va-cli.py report generate \
  --name "Weekly Vulnerability Report" \
  --format html \
  --days 7

# 5. View dashboard
./va-cli.py report dashboard
```

### Example 3: Compliance Tracking

```bash
# 1. Create compliance checklists
./va-cli.py checklist create \
  --name "SOC 2 Type II Compliance" \
  --category "Compliance"

# 2. Add compliance controls
./va-cli.py checklist add-item <checklist-id> \
  --title "Implement MFA for all users" \
  --priority critical \
  --due-days 30

./va-cli.py checklist add-item <checklist-id> \
  --title "Encrypt data at rest" \
  --priority critical

# 3. Track progress
./va-cli.py checklist list --status active

# 4. Generate compliance report
./va-cli.py report generate \
  --name "SOC 2 Compliance Status" \
  --type compliance \
  --format html
```

---

## Tips and Best Practices

### Checklist Management
- Use consistent naming conventions for checklists
- Categorize checklists by framework (OWASP, NIST, CIS, etc.)
- Set realistic due dates and assign owners
- Review and update checklist status regularly

### Vulnerability Tracking
- Always include CVE IDs when applicable
- Use consistent severity ratings
- Document affected systems clearly
- Update status as remediation progresses

### Reporting
- Generate reports regularly (weekly/monthly)
- Use HTML format for presentations
- Use JSON for integrations and automation
- Use CSV for data analysis in spreadsheets
- Archive reports with meaningful names

### Integration
- Use the API for automated scanning integration
- Schedule regular report generation
- Export data for SIEM integration
- Integrate with ticketing systems via API

---

## File Locations

- **Database**: `va_database.db` (SQLite)
- **Reports**: `reports/` directory
- **Configuration**: `.env` file
- **Logs**: Check console output

---

## Getting Help

```bash
# CLI help
./va-cli.py --help

# Command-specific help
./va-cli.py checklist --help
./va-cli.py report generate --help

# API documentation
# Start server and visit http://localhost:8000/docs
```

---

## Philosophy

The VA tool embodies the core principle from the README:

> **Shift from "fortress mentality" to "presumption of vulnerability"**

Use this tool to:
- **Identify** vulnerabilities quickly
- **Contextualize** them with checklists and priorities
- **Track** remediation progress
- **Measure** program efficacy through reports

The goal isn't to have zero vulnerabilities, but to manage them effectively and reduce time-to-remediation.
