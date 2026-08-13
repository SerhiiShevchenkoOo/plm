#!/usr/bin/env python3
"""
Dry-run: shows what signals the bot would generate without placing real orders.

Usage:
    python tools/dry_run.py
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
from newsapi import NewsApiClient
from bot.auth import get_client
from bot.collector import get_market_data, get_news_sentiment
from bot.analysis import generate_signal
from bot.risk import calc_bet_size

load_dotenv()

# Copy your MARKETS config from main.py here for testing
MARKETS = []
BANKROLL = float(os.getenv("BANKROLL_USDC", 200))


def main():
    client = get_client()
    news   = NewsApiClient(api_key=os.environ["NEWS_API_KEY"])

    for m in MARKETS:
        data      = get_market_data(client, m["market_id"])
        sentiment = get_news_sentiment(m["news_query"], news)
        signal    = generate_signal(data.yes_price, sentiment)
        bet_size  = calc_bet_size(signal.confidence, BANKROLL)

        print(f"\nMarket  : {data.question}")
        print(f"YES price: {data.yes_price:.4f}  |  Sentiment: {sentiment:.4f}")
        print(f"Signal  : {signal.action}  confidence={signal.confidence:.2f}")
        print(f"Reason  : {signal.reason}")
        if signal.action != "HOLD":
            print(f"Would bet: ${bet_size:.2f} USDC")


if __name__ == "__main__":
    main()
