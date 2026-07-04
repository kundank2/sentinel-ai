"""
Generates reports from an ArchitectureReport object.
"""
import json
import logging
from pathlib import Path
from .models import ArchitectureReport

logger = logging.getLogger(__name__)

class ArchitectureReportGenerator:
    """
    Generates human-readable and machine-readable reports from an
    ArchitectureReport.
    """

    def __init__(self, report: ArchitectureReport):
        self.report = report

    def generate_json(self, output_path: Path):
        """Saves the report as a JSON file."""
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(self.report.model_dump_json(indent=2))
            logger.info(f"Architecture report saved to {output_path}")
        except IOError as e:
            logger.error(f"Failed to write JSON report to {output_path}: {e}")

    def generate_markdown(self, output_path: Path):
        """Saves the report as a Markdown file."""
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(self.to_markdown())
            logger.info(f"Markdown architecture report saved to {output_path}")
        except IOError as e:
            logger.error(f"Failed to write Markdown report to {output_path}: {e}")

    def print_summary(self):
        """Prints a human-readable summary to the console."""
        print("\n" + "="*49)
        print("ARCHITECTURE VALIDATION REPORT")
        print("-" * 49)
        print(f"Overall Status: {self.report.status}")
        print(f"Total Violations: {self.report.summary.get('total_violations', 0)}")
        print(f"Circular Dependencies: {len(self.report.circular_dependencies)}")
        print("-" * 49)

        if self.report.violations:
            print("\nViolations:")
            for v in self.report.violations:
                print(f"- [{v.severity.value}] {v.message}")
                if v.source:
                    print(f"  Source: {v.source}")
                if v.target:
                    print(f"  Target: {v.target}")
        
        if self.report.circular_dependencies and not any(v.type == 'CIRCULAR_DEPENDENCY' for v in self.report.violations):
             print("\nCircular Dependencies:")
             for c in self.report.circular_dependencies:
                 print(f"- {' -> '.join(c.path)}")

        print("=" * 49)

    def to_markdown(self) -> str:
        """Converts the report to a Markdown string."""
        lines = [f"# Architecture Validation Report\n"]
        lines.append(f"**Overall Status:** {self.report.status}\n")
        lines.append(f"**Total Violations:** {self.report.summary.get('total_violations', 0)}")
        lines.append(f"**Circular Dependencies Found:** {len(self.report.circular_dependencies)}\n")

        if self.report.violations:
            lines.append("## Violations\n")
            for v in self.report.violations:
                lines.append(f"-   **[{v.severity.value}]**: {v.message}")
                if v.source:
                    lines.append(f"    -   **Source**: `{v.source}`")
                if v.target:
                    lines.append(f"    -   **Target**: `{v.target}`")
        
        return "\n".join(lines)
