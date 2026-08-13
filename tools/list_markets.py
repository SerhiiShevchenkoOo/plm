#!/usr/bin/env python3
"""
Helper script: lists available Polymarket markets with IDs and token IDs.
Run once to find market_id values for main.py MARKETS config.

Usage:
    python tools/list_markets.py
    python tools/list_markets.py --search "election"
"""
import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
from bot.auth import get_client
from bot.collector import list_markets

load_dotenv()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--search", help="Filter markets by keyword", default="")
    parser.add_argument("--limit", type=int, default=30)
    args = parser.parse_args()

    client  = get_client()
    markets = list_markets(client, limit=args.limit)

    for m in markets:
        question = m.get("question", "")
        if args.search and args.search.lower() not in question.lower():
            continue

        print(f"\n{'─'*70}")
        print(f"Question : {question}")
        print(f"market_id: {m.get('condition_id')}")
        for token in m.get("tokens", []):
            print(f"  {token['outcome']:4s} token_id: {token['token_id']}")


if __name__ == "__main__":
    main()
