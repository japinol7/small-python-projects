from io import BytesIO

from config import CHART_FILE_NAME, ITEMS_TO_SUMMARIZE_QTY

# Optional libs
try:
    import matplotlib.pyplot as plt
except Exception:
    plt = None

try:
    import plotly.graph_objects as plt_go
    from plotly.offline import plot as plotly_offline_plot
except Exception:
    plt_go = None
    plotly_offline_plot = None

from tools.logger.logger import log


def create_matplotlib_chart(owner, repo, summary, since_date=None):
    """Creates a horizontal bar chart as PNG bytes using matplotlib."""
    if plt is None:
        raise RuntimeError(
            "Matplotlib is required for PNG fallback chart (install matplotlib).")

    # Prepare data (top N contributors by total changes)
    top = sorted(
        summary["rows"], key=lambda r: r["additions"] + r["deletions"],
        reverse=True
        )[:ITEMS_TO_SUMMARIZE_QTY]
    usernames = [r["username"] for r in top][::-1]  # reverse for barh
    values = [r["additions"] + r["deletions"] for r in top][::-1]

    # Adaptive figure size: wider for more categories, capped for readability
    width = max(6.5, min(12.0, 0.7 * max(5, len(usernames))))
    height = max(4.5, min(8.5, 0.45 * max(5, len(usernames))))

    try:
        plt.style.use("seaborn-v0_8")
    except Exception:
        pass

    fig, ax = plt.subplots(figsize=(width, height))

    # Color palette (soft blue gradient)
    base_color = (37 / 255, 99 / 255, 235 / 255)  # Tailwind blue-600
    alt_color = (59 / 255, 130 / 255, 246 / 255)  # blue-500
    colors = []
    for i in range(len(values)):
        t = 0.25 + 0.6 * (i / max(1, len(values) - 1))
        # linear blend between base and alt
        colors.append((
            base_color[0] * (1 - t) + alt_color[0] * t,
            base_color[1] * (1 - t) + alt_color[1] * t,
            base_color[2] * (1 - t) + alt_color[2] * t,
            ))

    bars = ax.barh(
        usernames,
        values,
        color=colors,
        edgecolor=(1, 1, 1, 0.85),
        linewidth=1.0,
        )

    # Grid and spines
    ax.grid(axis="x", color="#d7dde5", linestyle="-", alpha=0.6)
    ax.grid(axis="y", visible=False)
    for spine in ["top", "right", "left", "bottom"]:
        ax.spines[spine].set_visible(False)

    # Axis labels and title
    ax.set_xlabel("Total Changes (additions + deletions)")
    title = f"Top Contributors — {owner}/{repo}"
    if since_date:
        title += f"\n(since {since_date.strftime('%Y-%m-%d')})"
    ax.set_title(title, fontsize=12, weight="bold")

    # Format x-axis ticks with thousands separators
    try:
        import matplotlib.ticker as mticker
        ax.xaxis.set_major_formatter(mticker.StrMethodFormatter('{x:,.0f}'))
    except Exception:
        pass

    # Annotate bar values at the end of each bar
    for bar, val in zip(bars, values):
        x = bar.get_width()
        y = bar.get_y() + bar.get_height() / 2
        label = f"{val:,}"
        ax.text(
            x + (max(values) * 0.01 if values else 1),
            y,
            label,
            va="center",
            ha="left",
            fontsize=9,
            color="#334155",
            )

    # Some padding on the right to fit labels
    ax.margins(x=0.08)

    plt.tight_layout()

    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=180)
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def create_plotly_div(owner, repo, summary, since_date=None):
    """Creates an interactive Plotly bar chart as a self-contained DIV."""
    if plt_go is None:
        raise RuntimeError("plotly not installed.")

    # Data: top N contributors
    top = sorted(
        summary["rows"], key=lambda r: r["additions"] + r["deletions"], reverse=True
        )[:ITEMS_TO_SUMMARIZE_QTY]
    usernames = [r["username"] for r in top]
    values = [r["additions"] + r["deletions"] for r in top]

    # Sizing: 38px per bar + header, with bounds
    height = max(320, min(820, 38 * max(5, len(usernames)) + 120))

    title = f"Top Contributors — {owner}/{repo}"
    bar = plt_go.Bar(
        x=values,
        y=usernames,
        orientation="h",
        marker=dict(
            color="#2563EB", line=dict(color="rgba(255,255,255,0.9)", width=1)),
        hovertemplate="%{y}: %{x:,}<extra></extra>",
        text=[f"{v:,}" for v in values],
        textposition="auto",
        insidetextanchor="middle",
        textfont=dict(size=12),
        insidetextfont=dict(color="#0D0D22"),
        outsidetextfont=dict(color="#93c5fd"),
        cliponaxis=False,
        )

    fig = plt_go.Figure(bar)

    # Layout tuning
    fig.update_layout(
        title=dict(
            text=title,
            x=0.02,
            xanchor="left",
            y=0.98,
            yanchor="top",
            font=dict(color="#bfdbfe", size=16)
            ),
        margin=dict(l=10, r=10, t=60, b=10),
        height=height,
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter, system-ui, -apple-system, "
                   "Segoe UI, Roboto, Helvetica, Arial",
            size=13,
            color="#B6B6EE"
            ),
        uniformtext=dict(mode="hide", minsize=10),
        hoverlabel=dict(
            bgcolor="rgba(15,23,42,0.9)",
            bordercolor="rgba(255,255,255,0.2)",
            font=dict(color="#e2e8f0", size=12),
            ),
        xaxis=dict(
            title="Total Changes (additions + deletions)",
            gridcolor="rgba(148,163,184,0.35)",
            zeroline=False,
            tickformat=",d",
            tickfont=dict(color="#B6B6EE", size=12),
            ),
        yaxis=dict(
            autorange="reversed",
            gridcolor="rgba(148,163,184,0.15)",
            tickfont=dict(size=12, color="#B6B6EE"),
            ),
        bargap=0.18,
        )

    subtitle = None
    if since_date:
        subtitle = f"since {since_date.strftime('%Y-%m-%d')}"

    # Subtitle annotation if needed
    if subtitle:
        fig.add_annotation(
            text=subtitle,
            x=0.02,
            y=1.06,
            xref="paper",
            yref="paper",
            showarrow=False,
            align="left",
            font=dict(size=12, color="#64748b"),
            )

    # Return full div (self-contained)
    return plotly_offline_plot(
        fig, include_plotlyjs='cdn', output_type='div')


def create_graphic_char_file(owner, repo, summary, since_date=None):
    """Creates a PNG chart file and returns its filename."""
    md_suffix = f"_{since_date.strftime('%Y%m%d')}" if since_date else ''
    chart_file_name = None

    try:
        png_bytes = create_matplotlib_chart(
            owner, repo, summary, since_date
            ) if plt is not None else None

        if png_bytes:
            chart_file_name = f"{CHART_FILE_NAME}{owner}_{repo}{md_suffix}.png"
            with open(chart_file_name, 'wb') as f:
                f.write(png_bytes)
            log.info(f"PNG chart saved: {chart_file_name}")

    except Exception as e:
        log.warning("Failed to create PNG chart:", e)
        chart_file_name = None

    return chart_file_name
