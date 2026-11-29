[![Competition](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![Rank](https://make.fun/badge/news-image-20261129/septiadini1996-sudo/the-sunday-record/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![Reward](https://make.fun/badge/news-image-20261129/septiadini1996-sudo/the-sunday-record/reward.svg)](https://make.fun/bounty/news-image-20261129)

# The Sunday Record

One image that sums up the world's news of **Sunday 29 November 2026**:
a broadsheet front page compiled from wire and public reports, with every
story's source named on the page and its status marked — first reported that
Sunday, a developing story, or a single-source claim.

## How it is made

- `tools/wirecopy.py` — the day's wire copy, kept by hand: headline, summary,
  source, region, desk and status for each story, plus the items the date
  check tossed for belonging to another day.
- `tools/render.py` — counts the page's own figures from that copy (stories,
  first reports, regions, desks, sources) and draws `entry.png` at
  1024×1024 with PIL.
- `main.ts` — the entry program: validates the checked-in `entry.png`
  (PNG signature, ≤ 1 MiB, ≤ 1024×1024) and copies it to `/output/entry.png`.
  It runs offline and writes the same bytes on every run.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Competition: [Sum up 29 November's world news in one image](https://make.fun/bounty/news-image-20261129)
