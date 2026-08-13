from dataclasses import dataclass

# Minimum price edge required to place a bet
MIN_EDGE = 0.08
# Minimum confidence to act
MIN_CONFIDENCE = 0.60


@dataclass
class Signal:
    action: str       # "BUY_YES" | "BUY_NO" | "HOLD"
    confidence: float # 0.0–1.0
    reason: str


def generate_signal(yes_price: float, sentiment_score: float) -> Signal:
    """
    Compares market-implied probability with sentiment-derived probability.
    Acts when the edge (mispricing) exceeds MIN_EDGE.
    """
    # Map sentiment -1..+1 to probability 0..1
    sentiment_prob = (sentiment_score + 1) / 2

    edge_yes = sentiment_prob - yes_price
    edge_no  = (1 - sentiment_prob) - (1 - yes_price)

    if edge_yes > MIN_EDGE and sentiment_prob >= MIN_CONFIDENCE:
        return Signal(
            action="BUY_YES",
            confidence=sentiment_prob,
            reason=f"sentiment={sentiment_score:.2f} > market={yes_price:.2f}, edge={edge_yes:.2f}",
        )

    if edge_no > MIN_EDGE and (1 - sentiment_prob) >= MIN_CONFIDENCE:
        return Signal(
            action="BUY_NO",
            confidence=1 - sentiment_prob,
            reason=f"market overpriced={yes_price:.2f}, edge={edge_no:.2f}",
        )

    return Signal(action="HOLD", confidence=0.0, reason="insufficient edge")
