"""File Naming Convention Enforcer - stdlib only (dry-run planner)."""
import re
from dataclasses import dataclass

@dataclass
class RenamePlan:
    old: str
    new: str
    issues: list

def clean_name(filename, date_prefix=""):
    if "." in filename:
        stem, ext = filename.rsplit(".", 1)
        ext = "." + ext.lower()
    else:
        stem, ext = filename, ""
    issues = []
    if " " in stem: issues.append("spaces")
    if stem != stem.lower(): issues.append("capital letters")
    if "_" in stem: issues.append("underscores")
    if re.search(r"[^A-Za-z0-9 _\-]", stem): issues.append("special characters")
    if re.search(r"\(\d+\)|copy|final|new", stem, re.I): issues.append("vague suffix (copy/final/new)")
    cleaned = stem.lower()
    cleaned = re.sub(r"[^a-z0-9]+", "-", cleaned).strip("-")
    cleaned = re.sub(r"-{2,}", "-", cleaned)
    if date_prefix and not cleaned.startswith(date_prefix):
        cleaned = f"{date_prefix}-{cleaned}"
    return cleaned + ext, issues

def plan_renames(filenames, date_prefix=""):
    plans, seen = [], {}
    for name in filenames:
        new, issues = clean_name(name, date_prefix)
        if new in seen and new != name:
            seen[new] += 1
            stem, dot, ext = new.rpartition(".")
            new = f"{stem}-{seen[new]}{dot}{ext}" if dot else f"{new}-{seen[new]}"
            issues.append("name collision - numbered")
        else:
            seen[new] = 1
        plans.append(RenamePlan(name, new, issues))
    return plans

def summary(plans):
    changed = [p for p in plans if p.old != p.new]
    return {"total": len(plans), "to_rename": len(changed), "already_clean": len(plans) - len(changed)}

def demo():
    files = ["My Resume FINAL (2).PDF", "Screenshot 2026-12-18 at 10.30.png",
             "project_report_v2.docx", "IMG_4021.JPG", "already-clean-name.txt",
             "Shabd Vyas Portfolio.html", "budget 2026.xlsx", "budget-2026.xlsx",
             "notes@@home!!.txt", "2026-12-18-meeting-notes.md"]
    plans = plan_renames(files, date_prefix="2026-12-18")
    for p in plans:
        mark = "->" if p.old != p.new else "OK"
        print(f"  {p.old:45s} {mark} {p.new}")
        if p.issues:
            print(f"      issues: {', '.join(p.issues)}")
    print("\nSummary:", summary(plans))
    print("Dry run only - review the plan before renaming real files.")


# --- Extra utilities (usable when importing this module) ---

def format_inr(amount):
    """Format a number in Indian style, e.g. 1234567 -> Rs12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = str(int(abs(round(amount))))
    if len(whole) <= 3:
        grouped = whole
    else:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    return f"{sign}Rs{grouped}"

def pct(part, whole, decimals=1):
    """Safe percentage helper that never divides by zero."""
    if not whole:
        return 0.0
    return round(part / whole * 100, decimals)

def clamp(value, low, high):
    """Keep a value inside an inclusive range."""
    return max(low, min(high, value))

def bar(value, maximum, width=24):
    """Small ASCII bar for terminal reports."""
    if maximum <= 0:
        return ""
    filled = int(clamp(value / maximum, 0, 1) * width)
    return "#" * filled + "-" * (width - filled)

def validate_positive(**values):
    """Raise ValueError listing any non-positive numeric inputs."""
    bad = [name for name, v in values.items() if isinstance(v, (int, float)) and v < 0]
    if bad:
        raise ValueError("Negative values not allowed: " + ", ".join(bad))
    return True

if __name__ == "__main__":
    demo()
