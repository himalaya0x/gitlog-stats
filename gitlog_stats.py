#!/usr/bin/env python3
"""Generate summary statistics from git history."""

import argparse
import json
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta


WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def get_log(repo_path, since=None, until=None):
    cmd = ["git", "-C", repo_path, "log", "--format=%H|%aN|%aI", "--no-merges"]
    if since:
        cmd.append(f"--since={since}")
    if until:
        cmd.append(f"--until={until}")

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error: {result.stderr.strip()}", file=sys.stderr)
        sys.exit(1)

    commits = []
    for line in result.stdout.strip().split("\n"):
        if not line:
            continue
        parts = line.split("|", 2)
        if len(parts) == 3:
            sha, author, date_str = parts
            dt = datetime.fromisoformat(date_str)
            commits.append({"sha": sha, "author": author, "date": dt})
    return commits


def make_bar(count, max_count, width=30):
    if max_count == 0:
        return ""
    bar_len = int(count / max_count * width)
    return "\u2588" * bar_len


def summary(commits):
    if not commits:
        print("No commits found.")
        return

    dates = [c["date"] for c in commits]
    authors = set(c["author"] for c in commits)
    first = min(dates)
    last = max(dates)

    print(f"  Period:  {first.date()} to {last.date()}")
    print(f"  Commits: {len(commits):,}")
    print(f"  Authors: {len(authors)}")

    days_span = (last.date() - first.date()).days + 1
    if days_span > 0:
        print(f"  Average: {len(commits) / days_span:.1f} commits/day")
    print()


def by_weekday(commits):
    counts = Counter()
    for c in commits:
        counts[c["date"].weekday()] += 1

    max_count = max(counts.values()) if counts else 0
    print("Commits by weekday:")
    for i, day in enumerate(WEEKDAYS):
        n = counts.get(i, 0)
        bar = make_bar(n, max_count)
        print(f"  {day}  {bar}  {n}")
    print()


def by_hour(commits):
    counts = Counter()
    for c in commits:
        counts[c["date"].hour] += 1

    max_count = max(counts.values()) if counts else 0
    print("Commits by hour:")
    for h in range(24):
        n = counts.get(h, 0)
        if n > 0:
            bar = make_bar(n, max_count, width=20)
            print(f"  {h:02d}   {bar}  {n}")
    print()


def by_author(commits):
    counts = Counter(c["author"] for c in commits)
    max_count = max(counts.values()) if counts else 0
    print("Commits by author:")
    for author, n in counts.most_common(20):
        bar = make_bar(n, max_count, width=20)
        print(f"  {author:<30s} {bar}  {n}")
    print()


def streaks(commits):
    days = sorted(set(c["date"].date() for c in commits))
    if not days:
        return

    longest = 1
    current = 1
    start = days[0]
    best_start = days[0]

    for i in range(1, len(days)):
        if (days[i] - days[i - 1]).days == 1:
            current += 1
        else:
            if current > longest:
                longest = current
                best_start = start
            current = 1
            start = days[i]

    if current > longest:
        longest = current
        best_start = start

    best_end = best_start + timedelta(days=longest - 1)
    print(f"Longest streak: {longest} days ({best_start.strftime('%b %d')} - {best_end.strftime('%b %d')})")

    day_counts = Counter(c["date"].date() for c in commits)
    busiest_day = max(day_counts, key=day_counts.get)
    print(f"Most active day: {busiest_day} ({day_counts[busiest_day]} commits)")
    print()


def main():
    parser = argparse.ArgumentParser(description="Git log statistics")
    parser.add_argument("repo", nargs="?", default=".", help="repository path")
    parser.add_argument("--since", help="start date (YYYY-MM-DD)")
    parser.add_argument("--until", help="end date (YYYY-MM-DD)")
    parser.add_argument("--by-weekday", action="store_true", help="show by weekday")
    parser.add_argument("--by-hour", action="store_true", help="show by hour")
    parser.add_argument("--by-author", action="store_true", help="show by author")
    parser.add_argument("--all", action="store_true", help="show all reports")
    parser.add_argument("--json", action="store_true", help="output as JSON")

    args = parser.parse_args()
    commits = get_log(args.repo, args.since, args.until)

    if args.json:
        data = {
            "total": len(commits),
            "authors": list(set(c["author"] for c in commits)),
            "by_weekday": dict(Counter(WEEKDAYS[c["date"].weekday()] for c in commits)),
            "by_hour": dict(Counter(c["date"].hour for c in commits)),
        }
        print(json.dumps(data, indent=2, default=str))
        return

    print()
    summary(commits)

    show_all = args.all or not any([args.by_weekday, args.by_hour, args.by_author])

    if args.by_weekday or show_all:
        by_weekday(commits)
    if args.by_hour or show_all:
        by_hour(commits)
    if args.by_author or show_all:
        by_author(commits)
    if show_all:
        streaks(commits)


if __name__ == "__main__":
    main()
