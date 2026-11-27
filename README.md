# Sum up 27 November's world news in one image

[![Competition](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/walta-exchange/news-image-20261127-akun1/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/walta-exchange/news-image-20261127-akun1/reward.svg)](https://make.fun/bounty/news-image-20261127)

Entry for the [news-image-20261127](https://make.fun/bounty/news-image-20261127)
bounty on make.fun: sum up the world's news of Friday 27 November 2026
in one image. A newspaper front page (`entry.png`, 1024x1024), drawn
with Pillow at build time by `gen_image.py`; `main.py` (standard
library only) copies those bytes to the output directory.

## The front page

- **Lead — Drones over Kuwait.** Iranian drones hit a vital site in
  Kuwait; two Italian Rheinmetall technicians were killed at an
  air-defence station, two more people were hurt, flights were
  diverted as Kuwait's airspace shut, and Tehran denied any role.
  (Reuters / CNN / WSJ, 26–27 Nov 2026.)
- **Bangkok — Refinery blast.** An explosion and fire at Bangchak's
  Phra Khanong refinery injured 9 people, 3 critically; all
  production units were shut down.
- **Markets — World stocks slide** as Trump tariffs shake markets
  (Nvidia -3.9%).
- **North Korea — Kim vows more nuclear weapons**, ignoring the US
  overture.
- **Also:** Black Friday opens in the US; Egypt tanker-fire toll 31;
  Hong Kong marks one year since the Wang Fuk Court tower fire.

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png` (1024x1024, under 1 MiB). The program is
deterministic: two runs write the same bytes. It uses no network.

## License

MIT — see `LICENSE`.
