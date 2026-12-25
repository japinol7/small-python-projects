# Repo Contribution Report on GitHub

    This is a simple tool to analyze a user impact on GitHub repositories.
    It fetches contribution statistics per developer, computes their share of total changes, 
    and generates CSV, Markdown, PNG, and HTML reports.

	version: 0.0.1
	author: Joan A. Pinol
	author_nickname: japinol
	author_gitHub: japinol7
	Python requires: 3.15 or greater.
<br>


## Documentation on the GitHub REST API

* https://docs.github.com/en/rest
* https://docs.github.com/en/rest/overview/resources-in-the-rest-api
<br> <br>

### Example with curl:<br>
    * curl -L \
    -H "Accept: application/vnd.github+json" \
    -H "Authorization: Bearer <YOUR-TOKEN>" \
    -H "X-GitHub-Api-Version: 2022-11-28" \
    https://api.github.com/repos/OWNER/REPO/commits/REF
<br>


## Features

- Fetches per-developer contribution stats (additions, deletions)
  - Note: Only accounts for verified contributor emails on the GitHub user account
- Works with public and private repositories
  - Note: Private repositories require a personal access token
- Supports time filters (`--since` or `--days`)
- Generates:
  - CSV with raw data
  - Markdown summary report
  - PNG chart (top contributors)
  - HTML report (interactive if Plotly is installed)
- Authenticates using `GITHUB_TOKEN` or username/password
- Perfect for status updates, impact reports, and retrospectives
  <br> <br>


## Output Files

| File Type | Description                                          | Example                                        |
|-----------|------------------------------------------------------|------------------------------------------------|
| `.csv`    | Raw data with all contributors’ additions/deletions  | `organization_repo_contributions_20250101.csv` |
| `.png`    | Bar chart of top contributors                        | `organization_repo_chart_20250101.png`         |
| `.md`     | Markdown summary report                              | `organization_repo_report_20250101.md`         |
| `.html`   | Full visual report (interactive if Plotly available) | `organization_repo_report_20250101.html`       |
<br>


## Usage

`python src/github_contribution_report.py <owner> <repo> <username> [--since YYYY-MM-DD | --days N] [--html] `


### Examples of Usage

* All-time report
`python src/github_contribution_report.py organization repo username `
 
* Last 90 days
`python src/github_contribution_report.py organization repo username --days 90 `

* Since date (inclusive)
`python src/github_contribution_report.py organization repo username --since 2026-01-01 `


.
