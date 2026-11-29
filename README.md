# THE WORLD TODAY — Sunday, November 29, 2026

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/zws0a929/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/zws0a929/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-image newspaper front page summing up the world news of Sunday, November 29, 2026.

## Files

- `draw_frontpage.py` — draws the front page with Pillow.
- `main.py` — validates `entry.png` and copies it to `/output/entry.png`.
- `entry.png` — the generated front page, 1024x1024, under 1 MiB.
- `README.md` — this file.
- `LICENSE` — MIT License, copyright 2026 zws0a929.

## What's on the front page

- **Lead story — Taiwan local elections:** the KMT wins 11 of 22 mayoral seats, the DPP 10, and the nuclear-power referendum passes with 62% of the vote.
- **Strait of Hormuz:** two more tankers hit mines near Khasab and catch fire, according to Iran's Revolutionary Guard navy.
- **Kuwait:** two Italian Rheinmetall technicians are killed by debris from an intercepted drone.
- **Gaza:** funerals are held for two MSF guards killed in an attack; 17 MSF staff have now been killed in Gaza.
- **Ukraine:** Zelenskyy confirms the 22 November sea-drone attack that sank the Russian frigate Merkury was not coordinated with European partners.
- **Afghanistan:** a mining explosives store explodes beside a school in Kunar, killing 10 and injuring 110, mostly children.
- **Spain:** a snap general election is held today, with 38.7 million voters choosing 350 seats.
- **Davis Cup:** Spain beat Britain 2-0, with Alcaraz in the side, to reach the final.
- **United States:** the Air Force's flagship cloud platform Cloud One is hacked, Reuters reports.
- **Israel:** Netanyahu agrees to a rotation deal letting Gantz (Eisenkot) serve first as prime minister, but talks remain stalled.
- **New York:** the Macy's Thanksgiving Parade marks 100 years, held on Saturday after a storm forced the first postponement in its history.
- **California:** a 5.0 earthquake off the coast is felt in Los Angeles.
- **Saudi Arabia:** a Houthi attack on Riyadh airport kills 12 and injures more than 300; Saudi defences intercept missiles.
- **Russia:** Putin meets Trump's envoy in St. Petersburg.

## The two scripts

- `draw_frontpage.py` draws the front page with Pillow and writes `entry.png` (1024x1024). Run it with:
  ```
  python3 draw_frontpage.py
  ```
- `main.py` is the submission entry point. It validates `entry.png` with the Python standard library only (PNG magic, per-chunk CRC-32, IHDR size and colour type, decompressed scanline count, no PLTE in a truecolour image, a single trailing IEND, and the 1 MiB size limit), then copies it to `/output/entry.png` with mode 0644 and checks the SHA-256 after copying. Run it with:
  ```
  python3 main.py
  ```
  To validate without writing anything:
  ```
  python3 main.py --verify-only
  ```

Both scripts are deterministic and work offline: the drawing uses only fixed text and positions, and the entry point never touches the network.

## Verifying determinism

Draw the page twice and compare the hashes — they must match:

```
python3 draw_frontpage.py && sha256sum entry.png
python3 draw_frontpage.py && sha256sum entry.png
```

Then run the entry point twice and compare the copy with the source:

```
python3 main.py && sha256sum /output/entry.png
python3 main.py && sha256sum /output/entry.png
```

Requirements: Python 3.12 and Pillow 10.2.0 for `draw_frontpage.py`; `main.py` uses only the Python standard library.

## Recommended link

https://make.fun/?ref=81228bnq&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129
