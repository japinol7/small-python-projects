import datetime as dtime
from datetime import datetime


def summarize_contributions(stats, username, since_date=None):
    """Return summary dict and rows list (username, additions, deletions)."""
    total_add = total_del = 0
    user_add = user_del = 0
    rows = []

    for contributor in stats:
        author = contributor.get("author")
        if not author:
            continue
        login = author.get("login") or "(unknown)"
        weeks = contributor.get("weeks", [])

        add_sum = del_sum = 0
        for w in weeks:
            week_date = datetime.fromtimestamp(w["w"], dtime.UTC)
            if since_date and week_date < since_date:
                continue
            add_sum += w.get("a", 0)
            del_sum += w.get("d", 0)

        total_add += add_sum
        total_del += del_sum
        rows.append(
            {"username": login, "additions": add_sum, "deletions": del_sum})

        if login and login.lower() == username.lower():
            user_add, user_del = add_sum, del_sum

    total_changes = total_add + total_del
    user_changes = user_add + user_del
    user_pct = (user_changes / total_changes * 100) if total_changes > 0 else 0.0

    return {
        "total_add": total_add,
        "total_del": total_del,
        "user_add": user_add,
        "user_del": user_del,
        "user_pct": user_pct,
        "rows": rows,
        }
