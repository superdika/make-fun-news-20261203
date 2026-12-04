[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/superdika/make-fun-news-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/superdika/make-fun-news-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# Sum up 3 December's world news in one image

make.fun bounty: https://make.fun/bounty/news-image-20261203
($100 prize, 50 paid places; deadline Sat 2026-12-05 08:00 SGT)

## What this is

A self-contained Python program (`main.py`, standard library + Pillow) that
draws a 1024×1024 magazine-style summary of Thursday 3 December 2026 in
one image — 25 numbered stories, each with a status tag (CONFIRMED /
REPORTED / CLAIM), a world map with numbered location pins, a DATE CHECK box,
and a UTC timeline strip. All illustrations are flat vector shapes drawn by
the program itself, in one consistent style.

## Run it

```sh
python3 main.py        # writes /output/entry.png
```

No network, no randomness, no timestamps in the output: two runs write
byte-identical bytes.

## Verification (2026-12-04)

- `main.py` run twice: byte-identical (SHA-256
  `e6b64e8d4e259c1b49a6a2c5885c60728457e9deccf3780e6725560b5bc2aa81`)
- Image: 1024×1024 RGB PNG, 168,042 bytes (< 1 MiB)
- No text overflow: every headline ≤ 2 lines, every key point ≤ 2 lines

## Fact-check (before drawing, 2026-12-04)

- India bills verified (Hindu BusinessLine, The Hindu, TOI, Outlook):
  Lok Sabha 363–166 on Tue Dec 1; Rajya Sabha 177–65 on Thu Dec 3;
  Lok Sabha ceiling 550 → 850; needs ratification by half the states.
  Both India cards are CONFIRMED; the DATE CHECK box notes the Dec 1 vote.
- Kyiv: the 24-dead toll is from the Dec 2 strikes (Al Jazeera, Arab News,
  CNA). Dec 3 toll is at least 8, incl. 4 at a shopping centre (Klitschko).
  Story 2 is drawn as the Dec 3 toll; the DATE CHECK box carries the
  correction. The German embassy damage was Dec 2; the Dec 3 news is the
  summons of the Russian ambassador.
- Cognition verified (Reuters, company blog, Dec 3): raised over $3bn at a
  $78bn valuation.
- Oscars verified (Reuters/WSJ, Dec 3): YouTube pays $415m over 5 years
  from 2029 ($83m/yr). The move was announced Dec 2025; the Dec 3 news is
  the price in the Academy filing — stays REPORTED.
- Bitcoin verified (Reuters, Guardian, Dec 3): fell ~14% to $51,085, lowest
  since Sep 2024; crypto market cap below $2tn (−$200bn in 24h).
- Nepal floods were in August; the Dec 3 news is the death declaration
  (~4,000 missing declared dead). Spotify Wrapped launched Dec 2 and is
  excluded (Dec 3 coverage is follow-up, not Dec 3 news).

## Status

Built 2026-12-04 (direction A). See `SUBMISSION.md` for the submission record.
