from pathlib import Path
import csv

from config import CONTRIBUTIONS_FILE_NAME, REPORT_FILE_NAME
from tools.logger.logger import log


def save_to_csv(owner, repo, summary, since_date=None):
    suffix = f"_{since_date.strftime('%Y%m%d')}" if since_date else ""
    filename = f"{CONTRIBUTIONS_FILE_NAME}{owner}_{repo}{suffix}.csv"

    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["username", "additions", "deletions"])
        writer.writeheader()
        writer.writerows(summary["rows"])

    log.info(f"CSV saved: {filename}")
    return filename


def save_to_markdown(
        owner, repo, username, summary, chart_file=None, since_date=None
    ):
    suffix = f"_{since_date.strftime('%Y%m%d')}" if since_date else ""
    filename = f"{REPORT_FILE_NAME}{owner}_{repo}{suffix}.md"

    if chart_file and chart_file.startswith('output'):
        chart_file = Path(chart_file).name

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"# GitHub Contribution Report\n\n")
        f.write(f"**Repository:** `{owner}/{repo}`  \n")
        f.write(f"**User:** `{username}`  \n")
        if since_date:
            f.write(f"**Since:** `{since_date.strftime('%Y-%m-%d')}`  \n")
        f.write("\n### Summary\n")
        f.write(f"- Additions: `{summary['user_add']:,}`\n")
        f.write(f"- Deletions: `{summary['user_del']:,}`\n")
        f.write("- Total project changes: "
                f"`{summary['total_add'] + summary['total_del']:,}`\n")
        f.write(f"- **User share:** `{summary['user_pct']:.2f}%`\n\n")
        if chart_file:
            f.write(f"![Top Contributors Chart]({chart_file})\n\n")
        f.write("---\n\n")
        f.write("### Top Contributors\n\n")
        f.write("| Username | Additions | Deletions |\n")
        f.write("|---|---:|---:|\n")

        for row in sorted(
                summary["rows"], key=lambda r: r["additions"] + r["deletions"],
                reverse=True)[:20]:
            f.write(
                f"| {row['username']} | {row['additions']:,} | {row['deletions']:,} |\n")

    log.info(f"Markdown saved: {filename}")
    return filename
