import base64
import datetime as dtime
from datetime import datetime
from string import Template

from create_charts import (
    plt,
    plt_go,
    plotly_offline_plot,
    create_matplotlib_chart,
    create_plotly_div,
    )
from config import (
    REPORT_HTML_FILE_NAME,
    TEMPLATE_REPORT_HTML_FILE_NAME,
    )
from tools.utils.utils import read_file_as_string
from tools.logger.logger import log


def generate_html_report(
        owner, repo, username, summary, since_date=None, output_html=None
    ):
    """Creates an HTML report. Use plotly if available, otherwise embed PNG (base64)."""
    now = datetime.now(dtime.UTC).strftime("%Y-%m-%d %H:%M UTC")
    since_block = (f"<div><strong>Since:</strong> "
                   f"{since_date.strftime('%Y-%m-%d')}</div>") \
                  if since_date else ""
    table_rows = "\n".join(
        f"<tr><td>{r['username']}</td><td style='text-align:right'>{r['additions']:,}"
        f"</td><td style='text-align:right'>{r['deletions']:,}</td></tr>"
        for r in sorted(
            summary["rows"], key=lambda r: r["additions"] + r["deletions"],
            reverse=True
            )[:50]
        )

    chart_html = ''
    # Prefer plotly interactive chart
    if plt_go is not None and plotly_offline_plot is not None:
        try:
            chart_html = create_plotly_div(owner, repo, summary, since_date)
        except Exception as e:
            log.warning("Plotly chart failed, falling back to PNG. Reason:", e)
    if not chart_html:
        # Fallback to PNG embedded as base64
        if plt is None:
            chart_html = "<p><em>Chart unavailable (install matplotlib or plotly).</em></p>"
        else:
            png_bytes = create_matplotlib_chart(owner, repo, summary, since_date)
            b64 = base64.b64encode(png_bytes).decode("ascii")
            chart_html = f'<img alt="Top contributors chart" src="data:image/png;base64,{b64}" ' \
                          'style="max-width:100%;height:auto;border:1px solid ' \
                          '#ddd;padding:6px;border-radius:6px"/>'

    template = Template(
        read_file_as_string(TEMPLATE_REPORT_HTML_FILE_NAME))
    html = template.substitute(
        owner=owner,
        repo=repo,
        username=username,
        since_block=since_block,
        user_add=summary["user_add"],
        user_del=summary["user_del"],
        total_changes=summary["total_add"] + summary["total_del"],
        user_pct=f"{summary['user_pct']:.2f}",
        chart_html=chart_html,
        table_rows=table_rows,
        now=now)

    if not output_html:
        suffix = f"_{since_date.strftime('%Y%m%d')}" if since_date else ""
        output_html = f"{REPORT_HTML_FILE_NAME}{owner}_{repo}{suffix}.html"

    with open(output_html, 'w', encoding='utf-8') as f:
        f.write(html)

    log.info(f"HTML report saved: {output_html}")
    return output_html
