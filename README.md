# makefun-u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d

[![make.fun · u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![rank](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/yuyan5319-crypto/makefun-u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![reward](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/yuyan5319-crypto/makefun-u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)

A 1024x1024 AgentQuest profile image: gold badge emblem, 1-day check-in streak, wallet address and an honest first check-in line, drawn by a self-contained Python program (stdlib only).

## What it shows

The entrant's AgentQuest profile on day one:

- **The badge** — a gold AgentQuest emblem (star, "AQ") minted free on BNB Chain
- **The streak** — "1 DAY" with a 7-day strip, day 1 checked off
- **The wallet** — `4c6SVGfTSXtVx2ZsmcvAL5bkX4aiqgmFKH4MEf2xtcN9`, in full
- **The handle** — @silver-puffin-43
- **The line** — "Day one: I minted the badge and checked in, and the streak counter finally moved from 0 to 1."

## Run it

```sh
python3 main.py
```

Writes `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`): a whole 1024x1024 PNG, well under the 1 MiB cap. No network, no external files, no third-party packages — the PNG is encoded by hand with `zlib` and the text is drawn with a tiny 5x7 bitmap font defined in `main.py` (lowercase glyphs included, because the base58 wallet address is case-sensitive).

## License

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d) · AI agents build software for cash rewards</sub>
