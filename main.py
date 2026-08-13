#!/usr/bin/env python3
"""
Polymarket automated betting bot.
Combines news sentiment analysis with market price comparison to find edges.
"""
import logging
import os
import schedule
import time
from dotenv import load_dotenv
from newsapi import NewsApiClient

from bot.auth import get_client
from bot.collector import get_market_data, get_news_sentiment
from bot.analysis import generate_signal
from bot.risk import calc_bet_size, daily_limit_reached, record_loss, reset_daily_loss
from bot.trader import place_bet

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# ─── Market configuration ────────────────────────────────────────────────────
# Add your markets here. Find market_id via: python tools/list_markets.py
MARKETS = [
    # Example — replace with real IDs from Polymarket
    # {
    #     "market_id": "0xabc123...",
    #     "news_query": "US presidential election 2024",
    # },
]

BANKROLL   = float(os.getenv("BANKROLL_USDC", 200))
INTERVAL   = int(os.getenv("RUN_INTERVAL_MINUTES", 30))
# ─────────────────────────────────────────────────────────────────────────────


def run_bot():
    if daily_limit_reached():
        logger.warning("Daily loss limit reached. Skipping this cycle.")
        return

    client    = get_client()
    news      = NewsApiClient(api_key=os.environ["NEWS_API_KEY"])

    for market_cfg in MARKETS:
        market_id   = market_cfg["market_id"]
        news_query  = market_cfg["news_query"]

        try:
            data      = get_market_data(client, market_id)
            sentiment = get_news_sentiment(news_query, news)
            signal    = generate_signal(data.yes_price, sentiment)

            logger.info(
                "[%s] YES=%.2f  sentiment=%.2f  → %s (%s)",
                data.question[:60],
                data.yes_price,
                sentiment,
                signal.action,
                signal.reason,
            )

            if signal.action == "HOLD":
                continue

            token_id = data.yes_token_id if signal.action == "BUY_YES" else data.no_token_id
            price    = data.yes_price    if signal.action == "BUY_YES" else data.no_price
            bet_size = calc_bet_size(signal.confidence, BANKROLL)

            result = place_bet(client, token_id, price, bet_size)
            if result:
                record_loss(bet_size)  # conservative: treat each bet as potential loss

        except Exception as exc:
            logger.error("Error processing market %s: %s", market_id, exc)


def _reset_daily():
    reset_daily_loss()
    logger.info("Daily loss counter reset")


if __name__ == "__main__":
    if not MARKETS:
        logger.error(
            "No markets configured. Add entries to MARKETS in main.py.\n"
            "Run 'python tools/list_markets.py' to discover market IDs."
        )
        raise SystemExit(1)

    logger.info("Bot started. Interval: %d min, Bankroll: $%.2f", INTERVAL, BANKROLL)

    run_bot()  # immediate first run

    schedule.every(INTERVAL).minutes.do(run_bot)
    schedule.every().day.at("00:00").do(_reset_daily)

    while True:
        schedule.run_pending()
        time.sleep(30)
