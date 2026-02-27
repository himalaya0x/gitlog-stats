# gitlog-stats

Generate summary statistics and charts from git history. Understand your coding patterns at a glance.

## Install

```bash
pip install gitlog-stats
```

Or run directly:

```bash
python3 gitlog_stats.py /path/to/repo
```

## Usage

```bash
# Summary stats for current repo
gitlog-stats .

# Specify a date range
gitlog-stats . --since 2024-01-01 --until 2024-12-31

# Show commits by author
gitlog-stats . --by-author

# Show commits by day of week
gitlog-stats . --by-weekday

# Show commits by hour
gitlog-stats . --by-hour

# Export as JSON
gitlog-stats . --json

# All reports
gitlog-stats . --all
```

## Output

```
$ gitlog-stats . --all

Repository: /Users/dev/project
Period: 2024-01-01 to 2024-12-31
Total commits: 847
Authors: 3

Commits by weekday:
  Mon  ████████████████████  142
  Tue  ██████████████████████████  178
  Wed  ████████████████████████████  189
  Thu  ██████████████████████  155
  Fri  ████████████████  112
  Sat  ███████  48
  Sun  ███  23

Commits by hour:
  09   ████████████  82
  10   ██████████████████  124
  11   ████████████████████  138
  14   ██████████████████████  152
  15   ████████████████████  135
  16   ██████████████  98

Most active day: 2024-03-15 (23 commits)
Longest streak: 34 days (Feb 12 - Mar 17)
Average: 2.3 commits/day
```

## Features

- Commit frequency by weekday, hour, month
- Author contribution breakdown
- Streak detection (longest active streak)
- Busiest days and quiet periods
- JSON export for further analysis
- Works with any git repository

## License

MIT
