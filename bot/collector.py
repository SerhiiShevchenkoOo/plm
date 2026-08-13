from dataclasses import dataclass
from newsapi import NewsApiClient
from py_clob_client.client import ClobClient
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()


@dataclass
class MarketData:
    market_id: str
    question: str
    yes_token_id: str
    no_token_id: str
    yes_price: float  # 0.0–1.0 probability
    no_price: float


def get_market_data(client: ClobClient, market_id: str) -> MarketData:
    """Fetches current YES/NO prices for a market."""
    market = client.get_market(market_id)
    tokens = {t["outcome"]: t["token_id"] for t in market["tokens"]}

    orderbook = client.get_order_book(tokens["Yes"])
    yes_price = float(orderbook["asks"][0]["price"]) if orderbook.get("asks") else 0.5

    return MarketData(
        market_id=market_id,
        question=market["question"],
        yes_token_id=tokens["Yes"],
        no_token_id=tokens["No"],
        yes_price=yes_price,
        no_price=round(1.0 - yes_price, 4),
    )


def get_news_sentiment(query: str, news_client: NewsApiClient) -> float:
    """Returns average compound sentiment score (-1 to +1) for a news query."""
    response = news_client.get_everything(
        q=query,
        language="en",
        sort_by="publishedAt",
        page_size=20,
    )
    scores = [
        _analyzer.polarity_scores(f"{a['title']} {a.get('description', '')}")["compound"]
        for a in response.get("articles", [])
    ]
    return sum(scores) / len(scores) if scores else 0.0


def list_markets(client: ClobClient, limit: int = 20) -> list[dict]:
    """Helper: prints available markets with their IDs and token IDs."""
    result = client.get_markets()
    return result.get("data", [])[:limit]
