import os

MAX_BET_USDC   = float(os.getenv("MAX_BET_USDC", 10))
MAX_DAILY_LOSS = float(os.getenv("MAX_DAILY_LOSS_USDC", 50))

_daily_loss = 0.0


def calc_bet_size(confidence: float, bankroll: float) -> float:
    """Quarter-Kelly criterion, capped at MAX_BET_USDC."""
    kelly = max(0.0, confidence - (1 - confidence))
    quarter_kelly = kelly / 4
    return round(min(bankroll * quarter_kelly, MAX_BET_USDC), 2)


def record_loss(amount: float):
    global _daily_loss
    _daily_loss += amount


def daily_limit_reached() -> bool:
    return _daily_loss >= MAX_DAILY_LOSS


def reset_daily_loss():
    global _daily_loss
    _daily_loss = 0.0
