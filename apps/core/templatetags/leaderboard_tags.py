from django import template
from apps.core.models import LeaderboardEntry

register = template.Library()


@register.simple_tag
def get_lrd_leaderboard(limit=10):
    entries = []

    # 1. Admin-managed toppers (editable anytime from /admin/)
    for row in LeaderboardEntry.objects.filter(is_active=True):
        total = int(row.total_marks or 200)
        score = round(float(row.score), 2)
        entries.append({
            "name": row.name,
            "city": row.city,
            "score": score,
            "total": total,
            "pct": round((score / total) * 100, 1) if total else 0.0,
            "is_real": False,
        })

    # 2. Real student scores from TestAttempt (auto-detects score & user fields)
    try:
        from apps.mocktests.models import TestAttempt
        field_names = {f.name for f in TestAttempt._meta.get_fields()}
        user_field = "student" if "student" in field_names else ("user" if "user" in field_names else None)

        if user_field:
            best_by_user = {}
            attempts = TestAttempt.objects.select_related(user_field, "mock_test").all()
            for att in attempts:
                u = getattr(att, user_field, None)
                if not u:
                    continue
                # Pick whichever score field has a value
                raw_score = getattr(att, "obtained_marks", None)
                if raw_score is None:
                    raw_score = getattr(att, "score", None)
                if raw_score is None:
                    continue
                score = round(float(raw_score), 2)
                if score <= 0:
                    continue

                total = getattr(att, "total_marks", None)
                if not total and getattr(att, "mock_test", None):
                    total = getattr(att.mock_test, "total_marks", 200)
                total = int(total or 200)

                prev = best_by_user.get(u.pk)
                if not prev or score > prev["score"]:
                    full_name = (u.get_full_name() or "").strip() or u.username
                    best_by_user[u.pk] = {
                        "name": full_name,
                        "city": "Gujarat (Live)",
                        "score": score,
                        "total": total,
                        "pct": round((score / total) * 100, 1) if total else 0.0,
                        "is_real": True,
                    }
            entries.extend(best_by_user.values())
    except Exception:
        pass

    # Sort by highest score (real student with higher score automatically takes #1)
    entries.sort(key=lambda x: (x["score"], x["pct"]), reverse=True)
    top_list = entries[:limit]
    for idx, item in enumerate(top_list, start=1):
        item["rank"] = idx
    return top_list
