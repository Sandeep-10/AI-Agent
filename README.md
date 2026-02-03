# Daily AI Update Agent

This lightweight AI agent pulls the latest AI research papers from arXiv and summarizes the last 24 hours of activity. It is designed to run on a schedule (cron, GitHub Actions, etc.) and output a daily digest in Markdown or JSON.

## Features
- Queries arXiv for recent AI-related submissions (cs.AI, cs.LG, cs.CL, cs.CV).
- Filters results to only the last 24 hours.
- Outputs a Markdown report or JSON feed.

## Usage

```bash
python3 daily_ai_digest.py
```

### Optional flags

```bash
python3 daily_ai_digest.py --query "cat:cs.AI" --max-results 25
python3 daily_ai_digest.py --json
```

## Scheduling

Example cron entry to run daily at 8 AM:

```cron
0 8 * * * /usr/bin/python3 /path/to/daily_ai_digest.py > /path/to/daily_ai_update.md
```

## Output sample

```markdown
# Daily AI Update

Found 5 new AI papers in the last 24 hours.

## Example Paper Title
- Link: https://arxiv.org/abs/1234.56789
- Published: 2024-01-01T12:00:00Z
- Summary: Short abstract summary here.
```
