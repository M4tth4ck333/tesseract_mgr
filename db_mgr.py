import datetime
import json
import os
from typing import Any

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, create_engine, inspect
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()
DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "teasesraect.db")


def report_to_node_data(report: "CodeAnalysisReport") -> dict[str, Any]:
    """Wandelt einen CodeAnalysisReport sicher (vor Session-Schluss) in NodeGraphNode-Daten um."""
    return {
        "kind": "code_analysis_report",
        "report_id": report.id,
        "scan_id": report.scan_id,
        "file_path": report.file_path,
        "issue_type": report.issue_type,
        "severity": report.severity,
        "description": report.description,
        "line_number": report.line_number,
        "code_snippet": report.code_snippet,
        "analysis_date": report.analysis_date.isoformat() if report.analysis_date else None,
        "status": report.status,
    }
