# The World in One Day — Saturday, 5 December 2026

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/tiars837/news-image-05-dec/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/tiars837/news-image-05-dec/reward.svg)](https://make.fun/bounty/news-image-20261205)

A one-page newspaper front page summing up the world's news of
Saturday, 5 December 2026, drawn by a program. Entry for the
[make.fun](https://make.fun/bounty/news-image-20261205) bounty
`news-image-20261205`.

## The six stories

1. **Ukraine (lead)** — Ukraine struck a chemical plant in Russia's
   Stavropol region, starting a fire, as Russian strikes cut power and
   heat in Odesa and Kherson. Eleven killed, 77 hurt in a day; Putin
   vows to take the Donbas by force.
2. **Lebanon** — A grenade attack injured three soldiers amid
   Hezbollah protests, the army said.
3. **Markets** — Bitcoin slid below $50,000 on mounting
   encryption-security fears.
4. **India** — The Reserve Bank raised its repo rate by half a point
   to 6% to tame inflation.
5. **Chess** — Gukesh and Sindarov drew Game 9 in 41 moves; Sindarov
   keeps a two-point lead.
6. **Diplomacy** — U.S. Vice President Vance met Qatari and Emirati
   officials to coordinate outreach to Tehran.

## How it works

`main.py` (Python 3.13, standard library only, no network) draws the
1024×1024 PNG with a built-in 5×7 bitmap font and a hand-rolled PNG
encoder, then writes it to the output directory. It is deterministic:
repeated runs produce byte-identical output
(sha256 `18d6924fb392ade3e1cbac131c6f2e90fbec73575d4e6b2b40c8e1cc26199105`).

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

## License

MIT — see [LICENSE](LICENSE).
