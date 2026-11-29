# THE WORLD TODAY — Sunday, November 29, 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/zws0a929/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/zws0a929/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page newspaper front page that sums up the world's news of
Sunday, November 29, 2026, in a single 1024×1024 image.

![THE WORLD TODAY — Sunday, November 29, 2026](entry.png)

## The stories on the front page

- **Lead — Taiwan:** the Kuomintang wins 11 of 22 county and city
  mayoralties, the DPP 10; the nuclear-energy referendum passes with
  62% — 7.43 million in favour, 4.56 million against.
- **Strait of Hormuz:** Iran's Revolutionary Guard navy says two more
  tankers struck mines near Khasab and exploded in flames.
- **Kuwait:** two Italian Rheinmetall technicians are killed by debris
  from an intercepted drone.
- **Gaza:** funerals are held for two Médecins Sans Frontières guards
  killed in an attack; 17 of the group's staff have now died in Gaza.
- **Ukraine:** Zelenskyy confirms the 22 November sinking of the
  frigate *Merkury* by sea drones was not coordinated with European
  partners beforehand.
- **Afghanistan:** a mining explosives store detonates beside a school
  in Kunar province — 10 dead, 110 wounded, mostly children.
- **Spain:** a snap general election is held today, 38.7 million
  voters choosing a 350-seat parliament.
- **In brief:** Davis Cup — Spain beat Britain 2–0 to reach the final,
  with Carlos Alcaraz in action; hackers hit Cloud One, the U.S. Air
  Force's flagship cloud platform (Reuters); Netanyahu backs a rotation
  deal letting Eisenkot serve first as prime minister, but talks remain
  deadlocked.
- **Also today:** the Macy's Thanksgiving Parade marks 100 years, held
  on Saturday after its first-ever storm delay; a 5.0 quake off
  California is felt in Los Angeles; a Houthi attack on Riyadh airport
  kills 12 and wounds more than 300, Saudi Arabia intercepting
  missiles; Putin meets Trump's envoy in St Petersburg.

## How it is built

`draw_frontpage.py` draws the front page with Pillow (build time
only): masthead, lead story, six story cards, an IN BRIEF band and an
ALSO TODAY strip, all from fixed text and fixed coordinates, so the
output is byte-for-byte reproducible. It writes `entry.png`
(1024×1024, under 1 MiB).

`main.py` is the submitted entry point (Python 3.13, standard library
only). It validates `entry.png` — PNG magic, every chunk's CRC-32,
IHDR 1024×1024 / 8-bit / RGB or RGBA, IDAT decompressing to exactly
the scanlines the header describes, no PLTE in a truecolour image,
single IEND with no trailing bytes, at most 1 MiB — then copies it to
`/output/entry.png` (mode 0644, via a fixed-name temporary file) and
confirms the copy with SHA-256 plus a determinism self-check.

## How to run

```sh
python3 draw_frontpage.py   # redraw entry.png (needs Pillow)
python3 main.py             # validate and write /output/entry.png
python3 main.py --verify-only   # validate only, write nothing
```

## License

MIT — see [LICENSE](LICENSE).

<sub>Entered on [make.fun](https://make.fun/?ref=81228bnq&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
