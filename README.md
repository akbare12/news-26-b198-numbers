# The World in One Day — Thursday 26 November 2026

[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b198-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b198-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

A newspaper front page summing up the world's news of **Thursday 26 November 2026** in one image: 38 stories across 7 regions.

**Front page:** Macy's 100th Thanksgiving Parade postponed by the storm (first weather postponement in 100 years) · India marks 18 years since the 26/11 Mumbai attacks · Gukesh holds Sindarov in a 60-move Game 3 draw in Geneva. Below: 10 picture cards, a dotted world map with 13 numbered pins, 25 more stories, a DATE CHECK box listing what was left out (other days), and a HOW SURE legend. Every story carries its source.

## How it works

- `gen.py` draws `entry.png` (1024x1024) with Pillow at build time.
- `main.py` (standard library only) copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`.

```sh
python3 gen.py
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Verified 27 Nov 2026: stdlib-only venv simulation passes (exit 0, identical bytes, output mode 0644); image read back and checked against the 12 defect patterns in the builder brief.

## License

SPDX-License-Identifier: MIT — see [LICENSE](LICENSE).
