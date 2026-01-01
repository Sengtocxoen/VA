# VA - Vulnerability Assessment

The modern cybersecurity paradigm has shifted from a fortress mentality—guarding the perimeter—to a presumption of vulnerability. In this environment, the efficacy of an information security program is not measured by the absence of vulnerabilities, but by the speed and accuracy with which they are identified, contextualized, and remediated.

## Overview

VA (Vulnerability Assessment) is a comprehensive tool designed to help security teams navigate their vulnerability management workflow through:

- **Checklist Management** - Organize security assessments, compliance checks, and remediation tasks
- **Vulnerability Tracking** - Track vulnerabilities from discovery to remediation
- **Report Generation** - Create detailed reports in multiple formats (HTML, JSON, CSV)
- **Dashboard Analytics** - Real-time metrics and progress tracking

## Features

### 🎯 Checklist System
- Create custom checklists for security audits (OWASP, NIST, CIS, etc.)
- Track progress with item-level status management
- Assign tasks with priorities and due dates
- Monitor completion rates in real-time

### 🔍 Vulnerability Management
- Log and track vulnerabilities with severity ratings
- Link CVE IDs and affected systems
- Monitor remediation progress
- Calculate average resolution times

### 📊 Reporting Engine
- Generate professional HTML reports with visualizations
- Export data as JSON for integrations
- Create CSV files for data analysis
- Customizable report types (summary, detailed, compliance, executive)

### 🚀 Easy Navigation
- **CLI Tool** - Command-line interface for all operations
- **REST API** - Full API with OpenAPI documentation
- **Docker Support** - Containerized deployment ready

## Quick Start

### Installation

```bash
# Clone and setup
git clone <repository-url>
cd VA
chmod +x setup.sh
./setup.sh

# Activate virtual environment
source venv/bin/activate

# Initialize with sample data
./va-cli.py init
```

### Basic Usage

```bash
# Check application status
./va-cli.py status

# View dashboard
./va-cli.py report dashboard

# Create a checklist
./va-cli.py checklist create --name "Security Audit"

# Add a vulnerability
./va-cli.py vuln add --title "SQL Injection" --severity critical

# Generate a report
./va-cli.py report generate --name "Monthly Report" --format html
```

For detailed usage instructions, see [USAGE_GUIDE.md](USAGE_GUIDE.md).

## Architecture

```
VA/
├── backend/              # Backend application
│   ├── models.py        # Database models
│   ├── database.py      # Database configuration
│   ├── services.py      # Business logic
│   ├── api.py           # FastAPI REST API
│   └── report_generator.py  # Report generation
├── va-cli.py            # Command-line interface
├── reports/             # Generated reports
└── USAGE_GUIDE.md       # Comprehensive usage guide
```

## Technology Stack

- **Backend**: Python 3.11, FastAPI, SQLAlchemy
- **Database**: SQLite (dev), PostgreSQL (production)
- **CLI**: Click, Tabulate
- **Reports**: Jinja2, ReportLab, Pandas
- **Deployment**: Docker, Docker Compose

## API Documentation

Start the API server:

```bash
python backend/api.py
```

Access interactive documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Docker Deployment

```bash
# Start with Docker Compose
docker-compose up -d

# Access API
curl http://localhost:8000/api/v1/checklists

# Stop services
docker-compose down
```

## Core Philosophy

This tool embodies a shift from reactive to proactive security:

1. **Identify** - Quickly discover and log vulnerabilities
2. **Contextualize** - Use checklists to prioritize and categorize
3. **Track** - Monitor remediation progress systematically
4. **Measure** - Generate reports to assess program efficacy

The goal isn't zero vulnerabilities—it's effective vulnerability management with rapid remediation cycles.

## Command Reference

### Checklist Commands
```bash
va-cli checklist create           # Create new checklist
va-cli checklist list             # List all checklists
va-cli checklist show <id>        # View checklist details
va-cli checklist add-item <id>    # Add item to checklist
va-cli checklist update-item <id> # Update item status
```

### Vulnerability Commands
```bash
va-cli vuln add        # Add new vulnerability
va-cli vuln list       # List vulnerabilities
va-cli vuln stats      # Show statistics
```

### Report Commands
```bash
va-cli report generate    # Generate new report
va-cli report list        # List generated reports
va-cli report dashboard   # View current dashboard
```

### Navigation Commands
```bash
va-cli init      # Initialize with sample data
va-cli status    # Show application status
```

## Use Cases

- **Security Audits** - Create comprehensive assessment checklists
- **Compliance** - Track SOC 2, ISO 27001, NIST compliance tasks
- **Vulnerability Remediation** - Manage vulnerability lifecycle
- **Reporting** - Generate stakeholder reports
- **Metrics** - Track security program KPIs

## Contributing

See [USAGE_GUIDE.md](USAGE_GUIDE.md) for development workflows and best practices.

## License

[Add your license here]
