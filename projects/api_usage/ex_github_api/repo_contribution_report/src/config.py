import os
from pathlib import Path

from version import version

APP_NAME = 'Repo Contribution Report'

ITEMS_TO_SUMMARIZE_QTY = 15

LOG_START_APP_MSG = f"Start app {APP_NAME} version: {version.get_version()}"
LOG_END_APP_MSG = f"End app {APP_NAME}"

TEMPLATES_FOLDER_NAME = os.path.join('templates')
TEMPLATE_REPORT_HTML_FILE_NAME = os.path.join(
    TEMPLATES_FOLDER_NAME, "html_report_template.html")

OUTPUT_FOLDER_NAME = os.path.join('output')
CHART_FILE_NAME = os.path.join(OUTPUT_FOLDER_NAME, "chart_")
CONTRIBUTIONS_FILE_NAME = os.path.join(OUTPUT_FOLDER_NAME, "contributions_")
REPORT_FILE_NAME = os.path.join(OUTPUT_FOLDER_NAME, "report_")
REPORT_HTML_FILE_NAME = os.path.join(OUTPUT_FOLDER_NAME, "report_")

GITHUB_API_BASE_URI = "https://api.github.com"
GITHUB_API_VERSION = '2022-11-28'
GITHUB_API_KEY_FOLDER = os.path.join(
    str(Path.home()), '.api_keys', 'github_api_keys')
GITHUB_API_TOKEN = os.path.join(
    GITHUB_API_KEY_FOLDER, 'github_read_access_token.key')
GITHUB_API_PER_PAGE = 50
GITHUB_API_PER_PAGE_MAX = 100
