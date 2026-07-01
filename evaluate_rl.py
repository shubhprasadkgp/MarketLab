import pickle
with open("models/qtable_V4.4.pkl", "rb") as f:
    q_table = pickle.load(f)

from src.rl_trader import RLTrader
import random
from src.exchange import Exchange
from src.trader import RandomTrader, MomentumTrader, MeanReversionTrader, MarketMakerTrader


INITIAL_CASH = 550
INITIAL_SHARES = 5
INITIAL_PRICE = 100
SIMULATION_DAYS = 200
MAX_ORDER_AGE = 20

profits = {
    "R1": 0,
    "R2": 0,
    "R3": 0,
    "R4": 0,
    # "R5": 0,
    # "R6": 0,
    # "R7": 0,
    # "R8": 0,
    # "R9": 0,
    # "R10": 0,
    # "R11": 0,
    "MM1": 0,
    "MM2": 0,
    "MT1": 0,
    "MT2": 0,
    "MR1": 0,
    "MR2": 0,
    "RL1": 0,
}

total_rl_trades = 0
total_rl_shares = 0

total_price_sum = 0
min_price = 1000
max_price = 0

for episode in range(400):

    episode_rl_trades = 0

    if episode % 10 == 0:
        progress = episode / 400
        filled = int(progress * 40)

        bar = (
            "█" * filled +
            "-" * (40 - filled)
        )

        print(
            f"\r[{bar}] "
            f"{episode}/400",
            end=""
        )

    traders = {
        trader.trader_id: trader
        for trader in [
            RandomTrader("R1", INITIAL_CASH, INITIAL_SHARES),
            RandomTrader("R2", INITIAL_CASH, INITIAL_SHARES),
            RandomTrader("R3", INITIAL_CASH, INITIAL_SHARES),
            RandomTrader("R4", INITIAL_CASH, INITIAL_SHARES),
            # RandomTrader("R5", INITIAL_CASH, INITIAL_SHARES),
            # RandomTrader("R6", INITIAL_CASH, INITIAL_SHARES),
            # RandomTrader("R7", INITIAL_CASH, INITIAL_SHARES),
            # RandomTrader("R8", INITIAL_CASH, INITIAL_SHARES),
            # RandomTrader("R9", INITIAL_CASH, INITIAL_SHARES),
            # RandomTrader("R10", INITIAL_CASH, INITIAL_SHARES),
            # RandomTrader("R11", INITIAL_CASH, INITIAL_SHARES),
            MarketMakerTrader("MM1", INITIAL_CASH, INITIAL_SHARES, 0.003),
            MarketMakerTrader("MM2", INITIAL_CASH, INITIAL_SHARES, 0.005),
            MomentumTrader("MT1", INITIAL_CASH, INITIAL_SHARES, 4),
            MomentumTrader("MT2", INITIAL_CASH, INITIAL_SHARES, 8),
            MeanReversionTrader("MR1", INITIAL_CASH, INITIAL_SHARES, 4),
            MeanReversionTrader("MR2", INITIAL_CASH, INITIAL_SHARES, 8),
            RLTrader("RL1", INITIAL_CASH, INITIAL_SHARES),
        ]
    }



    market_price = 100

    price_history = [market_price]

    traders["RL1"].q_table = q_table
    traders["RL1"].epsilon = 0



    totaltrades = 0
    leftovers = []
    order_id = 1

    exchange = Exchange()

    for day in range(SIMULATION_DAYS):


        for order in leftovers:
            order.age += 1

        new_leftovers = []

        for order in leftovers:

            if order.age > MAX_ORDER_AGE:

                trader = traders[order.trader_id]

                if order.action == "BUY":
                    trader.reserved_cash -= order.price

                else:
                    trader.reserved_shares -= order.quantity

            else:
                new_leftovers.append(order)

        leftovers = new_leftovers

        orders = leftovers.copy()

        for trader in traders.values():

            trader_orders = trader.generate_orders(
                market_price,
                price_history
            )

            for order in trader_orders:
                order.order_id = order_id
                orders.append(order)
                order_id += 1
        
        random.shuffle(orders)

        leftovers, today_trades = exchange.settle_day(
            orders,
            traders
        )



        for trade in today_trades:
            if (
                trade.buyer_id == "RL1"
                or
                trade.seller_id == "RL1"
            ):
                episode_rl_trades += 1



        if len(today_trades) > 0:
            market_price = (
                sum(trade.price for trade in today_trades)
                / len(today_trades)
            )
            market_price = round(market_price, 2)

        price_history.append(market_price)

        totaltrades += len(today_trades)



    for trader_id, trader in traders.items():

        wealth = (
            trader.cash +
            trader.shares * market_price
        )

        profit = (
            wealth -
            (INITIAL_CASH + INITIAL_SHARES * INITIAL_PRICE)
        )

        profits[trader_id] += profit
    
    total_rl_trades += episode_rl_trades
    total_rl_shares += traders["RL1"].shares

    total_price_sum += market_price
    min_price = min(min_price, market_price)
    max_price = max(max_price, market_price)
    # Episode finished


    # if episode % 50 == 0:
    #     print(
    #         f"\n{'='*50}\n"
    #         f"EPISODE : {episode}\n"
    #         f"PRICE    : {market_price:.2f}\n"
    #         f"Q STATES : {len(q_table)}\n"
    #         f"{'='*50}"
    #     )

results = []

for trader_id, total_profit in profits.items():

    results.append(
        (total_profit / 400, trader_id)
    )

results.sort(reverse=True)

print("\n----- LEADERBOARD -----\n")

for avg_profit, trader_id in results:

    print(
        f"{trader_id}: "
        f"{avg_profit:.2f}"
    )

print(
    f"Average RL trades per episode: "
    f"{total_rl_trades / 400:.2f}"
)
print(
    f"Average RL shares per episode: "
    f"{total_rl_shares / 400:.2f}"
)
print(
    f"Average Final Price: "
    f"{total_price_sum / 400:.2f}"
)
print(
    f"Final Price range: "
    f"{min_price:.2f} - {max_price:.2f}"
)
