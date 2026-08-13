# Polymarket Bot

Автоматичний бот для розміщення ставок на [Polymarket](https://polymarket.com) на основі сентимент-аналізу новин та технічного аналізу ціни ринку.

---

## Вимоги

- Python 3.10+
- Акаунт на Polymarket з підключеним MetaMask (мережа Polygon)
- Поповнений баланс USDC на гаманці Polymarket
- Безкоштовний API ключ NewsAPI → [newsapi.org](https://newsapi.org/register)

---

## Встановлення

```bash
git clone <repo>
cd polymarket-bot

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

---

## Налаштування

### 1. Створіть файл `.env`

```bash
cp .env.example .env
```

Заповніть значення у `.env`:

| Змінна | Де взяти | Приклад |
|---|---|---|
| `PRIVATE_KEY` | Експортуйте з MetaMask: Settings → Security → Export Private Key | `0xabc123...` |
| `POLY_API_KEY` | [polymarket.com/profile](https://polymarket.com/profile) → API Keys → Generate | `beb81ddc...` |
| `POLY_API_SECRET` | Там само | `abc...` |
| `POLY_API_PASSPHRASE` | Там само | `passphrase` |
| `NEWS_API_KEY` | [newsapi.org/account](https://newsapi.org/account) | `d3f2a1...` |
| `BANKROLL_USDC` | Ваш бюджет у USDC | `200` |
| `MAX_BET_USDC` | Максимум на одну ставку | `10` |
| `MAX_DAILY_LOSS_USDC` | Стоп-ліміт на день | `50` |
| `RUN_INTERVAL_MINUTES` | Як часто запускати цикл | `30` |

> **Безпека**: ніколи не комітьте `.env` у git — він вже є в `.gitignore`.

---

### 2. Знайдіть ринки для моніторингу

Виведіть список відкритих ринків:

```bash
python tools/list_markets.py
```

Пошук за ключовим словом:

```bash
python tools/list_markets.py --search "election"
python tools/list_markets.py --search "bitcoin" --limit 10
```

Виведення виглядає так:

```
──────────────────────────────────────────────────────────────────────
Question : Will Trump win the 2024 US Presidential Election?
market_id: 0xabc123def456...
  YES → token_id: 71321045...
  NO  → token_id: 52114670...
```

Скопіюйте `market_id` та `token_id` для використання в `main.py`.

---

### 3. Налаштуйте ринки у `main.py`

Відкрийте `main.py` і заповніть список `MARKETS`:

```python
MARKETS = [
    {
        "market_id": "0xabc123def456...",    # з tools/list_markets.py
        "news_query": "Trump election 2024", # запит для NewsAPI
    },
    {
        "market_id": "0xdef789...",
        "news_query": "Bitcoin price crash",
    },
]
```

**Поради щодо `news_query`**:
- Використовуйте англійську мову (NewsAPI краще покриває англомовні джерела)
- Будьте конкретні: `"Bitcoin ETF approval"` краще за `"bitcoin"`
- Перевірте результати на [newsapi.org/docs](https://newsapi.org/docs) перед запуском

---

## Тестовий запуск (без реальних ставок)

Перш ніж запускати з реальними грошима, перевірте сигнали:

```bash
python tools/dry_run.py
```

Скопіюйте ваш `MARKETS` з `main.py` до `tools/dry_run.py` (змінна `MARKETS`) і запустіть — бот покаже що б він робив, не розміщуючи ставок.

Приклад виводу:
```
Market   : Will Trump win the 2024 US Presidential Election?
YES price: 0.6200  |  Sentiment: 0.3140
Signal   : BUY_YES  confidence=0.66
Reason   : Сентимент 0.31 > ціна 0.62
Bet size : $4.20
```

---

## Запуск бота

```bash
source .venv/bin/activate
python main.py
```

Бот запускає один цикл одразу, потім повторює кожні `RUN_INTERVAL_MINUTES` хвилин. Логи виводяться в консоль:

```
2026-08-13 10:00:00 [INFO] [Will Trump win...] YES=0.62  sentiment=0.31  → BUY_YES (edge +0.04)
2026-08-13 10:00:01 [INFO] Ставка розміщена: order_id=xyz123, size=4.20, price=0.62
```

### Запуск у фоні (Linux)

```bash
nohup python main.py > bot.log 2>&1 &
tail -f bot.log  # перегляд логів
```

---

## Логіка прийняття рішень

```
Сентимент новин  →  нормалізується у ймовірність (0–1)
Ціна ринку (YES) →  поточна ринкова оцінка (0–1)

Edge = sentiment_prob - market_price

Якщо edge > 0.10  →  BUY_YES
Якщо -edge > 0.10 →  BUY_NO
Інакше            →  HOLD (пропустити)

Розмір ставки = ¼ критерію Келлі × bankroll,
                але не більше MAX_BET_USDC
```

---

## Структура проекту

```
polymarket-bot/
├── .env                  # ваші ключі (не комітити!)
├── .env.example          # шаблон
├── main.py               # головний цикл + конфіг MARKETS
├── requirements.txt
├── bot/
│   ├── auth.py           # підключення до Polymarket
│   ├── collector.py      # збір даних (ринок + новини)
│   ├── analysis.py       # генерація торгових сигналів
│   ├── trader.py         # розміщення ордерів
│   └── risk.py           # розмір ставки, денний ліміт
└── tools/
    ├── list_markets.py   # пошук ринків
    └── dry_run.py        # тест без реальних грошей
```

---

## Ризики та обмеження

> **Це програмне забезпечення надається «як є». Автоматична торгівля несе ризик повної втрати коштів.**

- Завжди починайте з мінімальних ставок ($1–2) і тестуйте кілька днів
- Сентимент-аналіз не є надійним — новини можуть запізнюватися або бути нерелевантними
- Polymarket може мати низьку ліквідність — великі ставки зрушать ціну проти вас
- Перевірте [Terms of Service](https://polymarket.com/tos) Polymarket перед використанням
