import sys
from datetime import datetime, timedelta, timezone

from github_client import GithubClient
from config import (
    GITHUB_API_TOKEN,
    LOG_START_APP_MSG,
    LOG_END_APP_MSG,
    )
from create_charts import create_graphic_char_file
from generate_reports import generate_html_report
from save_report_to_file import save_to_markdown, save_to_csv
from summarize_contributions import summarize_contributions
from tools.logger.logger import log
from tools.utils import utils


def main(argv):
    if len(argv) < 4:
        log.info("Usage: python github_contribution_report.py "
                 "<owner> <repo> <username> "
                 "[--since YYYY-MM-DD | --days N] [--html]")
        sys.exit(1)

    log.info(LOG_START_APP_MSG)

    owner, repo, username = argv[1:4]
    since_date = None
    want_html = "--html" in argv

    if "--since" in argv:
        idx = argv.index("--since")
        since_date = datetime.strptime(
            argv[idx + 1], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    elif "--days" in argv:
        idx = argv.index("--days")
        days = int(argv[idx + 1] if argv[idx + 1].isdigit() else 0)
        since_date = datetime.now(timezone.utc) - timedelta(days=days)

    client = GithubClient(
        api_token=utils.read_file_as_string(GITHUB_API_TOKEN).strip())

    stats = client.get_contributor_stats(repo, owner)
    summary = summarize_contributions(stats, username, since_date)

    log.info(
        "===== Contribution Summary =====\n"
        f"Repository: {owner}/{repo}\n"
        f"User: {username}\n"
        f"Since: {since_date and since_date.strftime('%Y-%m-%d') or 'All time'}\n"
        f"Additions: {summary['user_add']:,}\n"
        f"Deletions: {summary['user_del']:,}\n"
        f"User share: {summary['user_pct']:.2f}%\n"
        "================================")

    save_to_csv(owner, repo, summary, since_date)
    chart_file = create_graphic_char_file(owner, repo, summary, since_date)
    save_to_markdown(owner, repo, username, summary, chart_file, since_date)

    if want_html:
        generate_html_report(
            owner, repo, username, summary, since_date)

    log.info(LOG_END_APP_MSG)


if __name__ == "__main__":
    main(sys.argv)
