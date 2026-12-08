# Fleet Brief

A small toolkit for running a home GPU fleet as a measured business: it turns
live market prices, mining yields, and rental rates into a daily brief with
buy / hold / pass decisions.

Built for a real fleet in Tokyo: a Supermicro SYS-741GE-TNRT with dual
Xeon Max 9480 (128 GB HBM2e), RTX PRO 6000 Max-Q, RTX 5090s, DGX Sparks,
and a growing rack of used cards bought under strict payback rules.

## What it does

- **Payback calculator** — given a card's price, hashrate, power draw, the
  current mining yield (¥/TH/day), rental rate, and electricity price,
  computes daily net profit and months to break even, for mining, rental,
  and best-of-both operation.
- **Fork-safety check** — flags whether a GPU generation survives the
  Pearl PIP-3 FP8 fork (SM90 / SM100 / SM120 only), so a cheap Ada card
  is priced as a rental-only asset, not a miner.
- **Buy-line table** — the standing price lines the fleet buys at, with the
  reasoning attached, so a 3 a.m. listing can be judged in seconds.

## Quick start

```bash
python3 payback.py --price 195000 --hashrate 171 --watts 230 \
    --yield-per-th 2.16 --electricity 34.53 --rental-per-day 600
```

```
RTX 5070 Ti @ ¥195,000
  Pearl mining : +179 JPY/day -> 35.8 months
  GPU rental   : +600 JPY/day -> 10.7 months
  Best of both : rental-primary, mining fills idle gaps (+600 JPY/day)
  Fork-safe    : yes (SM120)
```

## Why

Consumer GPUs are depreciating assets with three revenue modes — local LLM
inference, mining, and rental — and the right answer changes weekly as
yields, fork schedules, and used prices move. Fleet Brief keeps the
arithmetic honest: every figure carries its electricity price, its yield
date, and its fork assumption, so decisions stay auditable.

## Roadmap

- Live listing watcher (Mercari / Yahoo Auctions / used shops) with
  instant alerts at buy lines
- Daily brief generation: overnight price moves, yield changes, and the
  one decision that matters today
- Inference-mode accounting: tokens/day valued against API prices

## License

MIT
