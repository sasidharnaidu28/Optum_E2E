"""
conftest.py – Project-level pytest configuration.

Every test run automatically:
  1. Prompts for the Salesforce extract filename at session start.
  2. Routes the pytest-html execution report  →  reports/pytest_<timestamp>.html
  3. Generates a ConfigComparison data report →  reports/comparison_<timestamp>.html

Usage:
    pytest tests/test_config_comparison.py
"""

import os
import sys
import pytest
from datetime import datetime
from playwright.sync_api import sync_playwright

# Make the services package importable from anywhere
sys.path.insert(0, os.path.dirname(__file__))

from services.Config_Comparison import ConfigComparison

# ── Timestamped paths ──────────────────────────────────────────────────────────
_RUN_TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
_REPORTS_DIR   = os.path.join(os.path.dirname(__file__), "reports")
_PYTEST_REPORT = os.path.join(_REPORTS_DIR, f"pytest_report_{_RUN_TIMESTAMP}.html")
_DATA_REPORT   = os.path.join(_REPORTS_DIR, f"comparison_{_RUN_TIMESTAMP}.html")  # updated after CC init
_EXTRACT_DIR   = os.path.join(os.path.dirname(__file__), "Extract")

# Populated at session start; reused by tests and session-finish report
SF_FILENAME = None
CC_INSTANCE = None   # single ConfigComparison for the whole session


@pytest.fixture(scope="session")
def browser():
    """Playwright browser fixture for web automation tests"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        yield browser
        browser.close()


def _make_report_filename(cc: "ConfigComparison") -> str:
    """Build the data-report filename from client name + client ID in the SF sheet."""
    try:
        client_name = str(cc.df_sf["name"].iloc[0]).strip()
        client_id   = str(cc.df_sf["client_id"].iloc[0]).strip()
        # Sanitise: replace spaces / slashes with underscores
        safe_name = client_name.replace(" ", "_").replace("/", "_")
        safe_id   = client_id.replace(" ", "_")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{safe_name}_{safe_id}_E2E_Report_{timestamp}.html"
    except Exception:
        return f"comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"


def pytest_configure(config):
    """Prompt for the SF filename, create ConfigComparison (downloads config
    extract via API), then set up reports."""
    global SF_FILENAME, CC_INSTANCE, _DATA_REPORT

    # Check if running web tests only (skip ConfigComparison setup)
    test_paths = config.option.file_or_dir if hasattr(config.option, 'file_or_dir') else []
    is_web_test_only = any("test_web" in str(path) for path in test_paths)
    
    if not hasattr(config, "workerinput") and not is_web_test_only:
        with open("/dev/tty") as tty:
            sys.stdout.write("\nEnter SF extract filename: ")
            sys.stdout.flush()
            sf_filename = tty.readline().strip()
        if not sf_filename:
            pytest.exit("[ERROR] SF extract filename is required.", returncode=1)

        sf_path = os.path.join(_EXTRACT_DIR, sf_filename)
        if not os.path.isfile(sf_path):
            pytest.exit(
                f"[ERROR] {sf_filename} SalesForce Extract is not available",
                returncode=1,
            )

        SF_FILENAME = sf_filename

        # Create the instance once; _load_data reads client_id from the SF
        # sheet and downloads a fresh config extract via the API.
        try:
            CC_INSTANCE = ConfigComparison(sf_filename=SF_FILENAME)
        except Exception as exc:
            pytest.exit(f"[ERROR] Failed to initialise ConfigComparison: {exc}", returncode=1)

        # Build the report filename now that we have the SF client data
        _DATA_REPORT = os.path.join(_REPORTS_DIR, _make_report_filename(CC_INSTANCE))

    os.makedirs(_REPORTS_DIR, exist_ok=True)

    # Wire up pytest-html if the plugin is installed
    try:
        config.option.htmlpath            = _PYTEST_REPORT
        config.option.self_contained_html = True
        print(f"[Reports] Pytest HTML report → {_PYTEST_REPORT}")
    except AttributeError:
        pass  # pytest-html not present; skip gracefully


def pytest_sessionfinish(session, exitstatus):
    """After all tests complete, generate the ConfigComparison HTML data report."""
    if CC_INSTANCE is None:
        print("\n[Reports] Skipping comparison report (no CC_INSTANCE).")
        return
    try:
        print("\n[Reports] Generating comparison data report …")
        CC_INSTANCE.validate_client_sheet()
        CC_INSTANCE.validate_affiliation_sheet()
        CC_INSTANCE.validate_plan_sheet()
        CC_INSTANCE.validate_activity_sheet()
        CC_INSTANCE.generate_html_report(output_path=_DATA_REPORT)
        print(f"[Reports] Comparison report  → {_DATA_REPORT}")
    except Exception as exc:
        print(f"\n[Reports] WARNING: Could not generate comparison report: {exc}")
