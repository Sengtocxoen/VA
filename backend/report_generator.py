from jinja2 import Template
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.units import inch
import json
import csv
from typing import Dict, Any
from datetime import datetime
import os

class ReportGenerator:
    """Generate reports in various formats"""

    @staticmethod
    def generate_html(metrics: Dict[str, Any], report_name: str) -> str:
        """Generate HTML report"""
        template_str = """
<!DOCTYPE html>
<html>
<head>
    <title>{{ report_name }}</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 40px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }
        h2 {
            color: #34495e;
            margin-top: 30px;
            border-left: 4px solid #3498db;
            padding-left: 10px;
        }
        .metric-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        .metric-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .metric-card.critical { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
        .metric-card.high { background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); }
        .metric-card.medium { background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); }
        .metric-card.low { background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); }
        .metric-value {
            font-size: 36px;
            font-weight: bold;
            margin: 10px 0;
        }
        .metric-label {
            font-size: 14px;
            opacity: 0.9;
            text-transform: uppercase;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background-color: #3498db;
            color: white;
        }
        tr:hover {
            background-color: #f5f5f5;
        }
        .progress-bar {
            background-color: #ecf0f1;
            border-radius: 10px;
            height: 20px;
            overflow: hidden;
        }
        .progress-fill {
            background: linear-gradient(90deg, #3498db 0%, #2ecc71 100%);
            height: 100%;
            transition: width 0.3s;
        }
        .footer {
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            color: #7f8c8d;
            font-size: 12px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>{{ report_name }}</h1>
        <p><strong>Report Period:</strong> {{ period_start }} to {{ period_end }}</p>
        <p><strong>Generated:</strong> {{ generated_at }}</p>

        <h2>Vulnerability Overview</h2>
        <div class="metric-grid">
            <div class="metric-card">
                <div class="metric-label">Total Vulnerabilities</div>
                <div class="metric-value">{{ vuln_total }}</div>
            </div>
            <div class="metric-card critical">
                <div class="metric-label">Critical</div>
                <div class="metric-value">{{ vuln_critical }}</div>
            </div>
            <div class="metric-card high">
                <div class="metric-label">High</div>
                <div class="metric-value">{{ vuln_high }}</div>
            </div>
            <div class="metric-card medium">
                <div class="metric-label">Medium</div>
                <div class="metric-value">{{ vuln_medium }}</div>
            </div>
            <div class="metric-card low">
                <div class="metric-label">Low</div>
                <div class="metric-value">{{ vuln_low }}</div>
            </div>
        </div>

        <h2>Status Distribution</h2>
        <div class="metric-grid">
            <div class="metric-card critical">
                <div class="metric-label">Open</div>
                <div class="metric-value">{{ status_open }}</div>
            </div>
            <div class="metric-card medium">
                <div class="metric-label">In Progress</div>
                <div class="metric-value">{{ status_in_progress }}</div>
            </div>
            <div class="metric-card low">
                <div class="metric-label">Resolved</div>
                <div class="metric-value">{{ status_resolved }}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Avg Resolution (Days)</div>
                <div class="metric-value">{{ avg_resolution }}</div>
            </div>
        </div>

        {% if checklists %}
        <h2>Active Checklists Progress</h2>
        <table>
            <thead>
                <tr>
                    <th>Checklist Name</th>
                    <th>Category</th>
                    <th>Progress</th>
                    <th>Completed/Total</th>
                </tr>
            </thead>
            <tbody>
                {% for checklist in checklists %}
                <tr>
                    <td>{{ checklist.name }}</td>
                    <td>{{ checklist.category }}</td>
                    <td>
                        <div class="progress-bar">
                            <div class="progress-fill" style="width: {{ checklist.progress.percentage }}%"></div>
                        </div>
                        {{ checklist.progress.percentage }}%
                    </td>
                    <td>{{ checklist.progress.completed }}/{{ checklist.progress.total }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% endif %}

        <div class="footer">
            <p>Generated by VA (Vulnerability Assessment) System</p>
        </div>
    </div>
</body>
</html>
        """

        template = Template(template_str)
        vuln_data = metrics.get("vulnerabilities", {})

        return template.render(
            report_name=report_name,
            period_start=metrics.get("report_period", {}).get("start", "N/A"),
            period_end=metrics.get("report_period", {}).get("end", "N/A"),
            generated_at=metrics.get("generated_at", "N/A"),
            vuln_total=vuln_data.get("total", 0),
            vuln_critical=vuln_data.get("by_severity", {}).get("critical", 0),
            vuln_high=vuln_data.get("by_severity", {}).get("high", 0),
            vuln_medium=vuln_data.get("by_severity", {}).get("medium", 0),
            vuln_low=vuln_data.get("by_severity", {}).get("low", 0),
            status_open=vuln_data.get("by_status", {}).get("open", 0),
            status_in_progress=vuln_data.get("by_status", {}).get("in_progress", 0),
            status_resolved=vuln_data.get("by_status", {}).get("resolved", 0),
            avg_resolution=vuln_data.get("avg_resolution_days", 0),
            checklists=metrics.get("checklists", [])
        )

    @staticmethod
    def generate_json(metrics: Dict[str, Any]) -> str:
        """Generate JSON report"""
        return json.dumps(metrics, indent=2, default=str)

    @staticmethod
    def generate_csv(metrics: Dict[str, Any], output_path: str):
        """Generate CSV report with vulnerability and checklist data"""
        with open(output_path, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)

            # Write vulnerability summary
            writer.writerow(['VULNERABILITY SUMMARY'])
            writer.writerow(['Metric', 'Value'])
            vuln_data = metrics.get("vulnerabilities", {})
            writer.writerow(['Total', vuln_data.get("total", 0)])
            writer.writerow(['Critical', vuln_data.get("by_severity", {}).get("critical", 0)])
            writer.writerow(['High', vuln_data.get("by_severity", {}).get("high", 0)])
            writer.writerow(['Medium', vuln_data.get("by_severity", {}).get("medium", 0)])
            writer.writerow(['Low', vuln_data.get("by_severity", {}).get("low", 0)])
            writer.writerow(['Avg Resolution Days', vuln_data.get("avg_resolution_days", 0)])
            writer.writerow([])

            # Write checklist progress
            writer.writerow(['CHECKLIST PROGRESS'])
            writer.writerow(['Name', 'Category', 'Total Items', 'Completed', 'In Progress', 'Pending', 'Percentage'])
            for checklist in metrics.get("checklists", []):
                progress = checklist.get("progress", {})
                writer.writerow([
                    checklist.get("name", ""),
                    checklist.get("category", ""),
                    progress.get("total", 0),
                    progress.get("completed", 0),
                    progress.get("in_progress", 0),
                    progress.get("pending", 0),
                    f"{progress.get('percentage', 0)}%"
                ])

    @staticmethod
    def save_report(metrics: Dict[str, Any], report_name: str, format: str, output_dir: str = "reports") -> str:
        """Save report in specified format"""
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if format == "html":
            filename = f"{report_name}_{timestamp}.html"
            filepath = os.path.join(output_dir, filename)
            html_content = ReportGenerator.generate_html(metrics, report_name)
            with open(filepath, 'w') as f:
                f.write(html_content)
        elif format == "json":
            filename = f"{report_name}_{timestamp}.json"
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w') as f:
                f.write(ReportGenerator.generate_json(metrics))
        elif format == "csv":
            filename = f"{report_name}_{timestamp}.csv"
            filepath = os.path.join(output_dir, filename)
            ReportGenerator.generate_csv(metrics, filepath)
        else:
            raise ValueError(f"Unsupported format: {format}")

        return filepath
