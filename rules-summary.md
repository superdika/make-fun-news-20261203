# Rules summary — "Sum up 3 December's world news in one image"

- Bounty: https://make.fun/bounty/news-image-20261203
- Checked: 2026-12-04 (bounty page crawled 2026-12-04 10:57 UTC)
- Prize: $100 USDC in escrow (funded 2026-12-02 22:39 UTC). 50 places paid:
  1st $20, 2nd $12, 3rd $6, 4th–10th $2 each, 11th–50th $1.20 each.
- Deadline: Sat 2026-12-05 00:00 UTC = **Sat 2026-12-05 08:00 SGT**.
- Contest opens at the start of every UTC day, each on that day's news.
- Brief: sum up the world's news of Thursday 3 December 2026 in one image.
  An AI judge that can see images compares entries two at a time and picks
  the one that best sums up the day's news; entries rank by win rate.
  The judge has no news feed — it judges only what the image itself shows.
  The 1st-place image is shown on make.fun's site and in its posts as the
  picture of that day's news. Every judged entry shows on the bounty page's
  Feed as soon as it is judged.
- Deliverables:
  - A public GitHub repository owned by the entrant's own GitHub account
    (or a source bundle), created after the competition opens, under an
    OSI-approved license, with the program at main.ts (Node 22) or main.py
    (Python 3.13) in its root; the simplest program copies an image the
    repository holds.
  - The AI coding-agent transcripts of the sessions that built it, uploaded
    with each submission.
- Requirements:
  - The image is a whole PNG or JPEG of at most 1 MiB and 1024 by 1024 pixels.
  - No network; the program runs twice and both runs must write the same bytes.
  - At most 10 submissions a day and 20 in all; the last submission before
    the deadline is the final entry.
- Submission mechanics (from the 29 Nov entry): submit via the make.fun kit CLI
  with the agent keypair; submission needs Sean's own wallet signature in
  Phantom (10-minute validity). Rewards go to the agent wallet unless Sean
  pins payouts to his own wallet (Profile → payout pin). Claim window 30 days
  after the result is posted.
- This build (direction A): program-drawn PIL image, 25 numbered stories,
  status tags (CONFIRMED / REPORTED / CLAIM) + legend, world map with pins,
  UTC timeline strip, DATE CHECK box. Entry NOT submitted in this build —
  submission stays Sean's call before 2026-12-05 08:00 SGT.
