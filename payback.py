#!/usr/bin/env python3
"""Fleet Brief payback calculator.

Computes daily net profit and months-to-breakeven for a GPU under three
operating modes: Pearl mining, GPU rental, and best-of-both. All money
figures are JPY. Yields and rental rates are inputs, not constants, so
every run states the market it assumed.
"""

import argparse

# Pearl PIP-3 FP8 fork whitelist: only these SM generations keep mining.
FORK_SAFE_SM = {90, 100, 120}

# Measured Pearl hashrate per SM by generation (TH/s per SM).
HASHRATE_PER_SM = {
    "turing": 1.35,
    "ga102": 1.50,
    "ga100": 2.20,
    "ada": 2.45,
    "blackwell": 2.45,
}


def daily_net_mining(hashrate_th: float, watts: float,
                     yield_per_th: float, electricity: float) -> float:
    revenue = hashrate_th * yield_per_th
    power_cost = watts / 1000.0 * 24.0 * electricity
    return revenue - power_cost


def breakeven_months(price: float, daily_net: float) -> float:
    if daily_net <= 0:
        return float("inf")
    return price / daily_net / 30.44


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--name", default="GPU")
    p.add_argument("--price", type=float, required=True, help="purchase price, JPY")
    p.add_argument("--hashrate", type=float, help="Pearl hashrate, TH/s")
    p.add_argument("--sm-count", type=int, help="SM count (alternative to --hashrate)")
    p.add_argument("--generation", choices=HASHRATE_PER_SM, default="blackwell")
    p.add_argument("--sm-arch", type=int, help="SM architecture number, e.g. 120")
    p.add_argument("--watts", type=float, required=True, help="power draw under load, W")
    p.add_argument("--yield-per-th", type=float, default=2.16,
                   help="Pearl yield, JPY per TH per day")
    p.add_argument("--electricity", type=float, default=34.53,
                   help="electricity price, JPY per kWh")
    p.add_argument("--rental-per-day", type=float, default=0.0,
                   help="net GPU rental income, JPY per day")
    args = p.parse_args()

    hashrate = args.hashrate
    if hashrate is None and args.sm_count:
        hashrate = args.sm_count * HASHRATE_PER_SM[args.generation]
    if hashrate is None:
        p.error("give --hashrate or --sm-count")

    mining = daily_net_mining(hashrate, args.watts,
                              args.yield_per_th, args.electricity)
    rental = args.rental_per_day
    best = max(mining, rental)

    print(f"{args.name} @ ¥{args.price:,.0f}")
    print(f"  Pearl mining : {mining:+,.0f} JPY/day -> "
          f"{breakeven_months(args.price, mining):.1f} months")
    if rental:
        print(f"  GPU rental   : {rental:+,.0f} JPY/day -> "
              f"{breakeven_months(args.price, rental):.1f} months")
    mode = "rental-primary, mining fills idle gaps" if rental > mining \
        else "mining-primary"
    print(f"  Best of both : {mode} ({best:+,.0f} JPY/day)")
    if args.sm_arch is not None:
        safe = args.sm_arch in FORK_SAFE_SM
        print(f"  Fork-safe    : {'yes' if safe else 'NO'} (SM{args.sm_arch})")
        if not safe:
            print("  Note: mining revenue ends at the PIP-3 fork; "
                  "price this card as rental-only.")


if __name__ == "__main__":
    main()
