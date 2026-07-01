from src.rl_trader import RLTrader
import random
from src.exchange import Exchange
from src.trader import RandomTrader, MomentumTrader, MeanReversionTrader, MarketMakerTrader


INITIAL_CASH = 550
INITIAL_SHARES = 5
INITIAL_PRICE = 100
SIMULATION_DAYS = 200
MAX_ORDER_AGE = 20

epsilon = 1.0
q_table = {}


for episode in range(1000):

    traders = {
        trader.trader_id: trader
        for trader in [
            RandomTrader("R1", INITIAL_CASH, INITIAL_SHARES),
            RandomTrader("R2", INITIAL_CASH, INITIAL_SHARES),
            RandomTrader("R3", INITIAL_CASH, INITIAL_SHARES),
            RandomTrader("R4", INITIAL_CASH, INITIAL_SHARES),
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

    rl_trader = traders["RL1"]

    rl_trader.q_table = q_table
    rl_trader.epsilon = epsilon





    previous_wealth = (rl_trader.cash + rl_trader.shares * market_price)
    previous_bnh_wealth = (INITIAL_CASH + INITIAL_SHARES * market_price)







    totaltrades = 0
    leftovers = []
    order_id = 1

    exchange = Exchange()

    for day in range(SIMULATION_DAYS):

        state = rl_trader.discretize_state(
            rl_trader.get_state(
                price_history,
                rl_trader.initial_cash,
                rl_trader.initial_shares
            )
        )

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



            if trader.trader_id == "RL1":

                if len(trader_orders) == 0:
                    action = 0

                elif trader_orders[0].action == "BUY":
                    action = 1

                else:
                    action = 2



            for order in trader_orders:
                order.order_id = order_id
                orders.append(order)
                order_id += 1
        
        random.shuffle(orders)

        leftovers, today_trades = exchange.settle_day(
            orders,
            traders
        )

        if len(today_trades) > 0:
            market_price = (
                sum(trade.price for trade in today_trades)
                / len(today_trades)
            )
            market_price = round(market_price, 2)

        price_history.append(market_price)

        totaltrades += len(today_trades)






        current_wealth = (
            rl_trader.cash +
            rl_trader.shares * market_price
        )
        current_bnh_wealth = (
            INITIAL_CASH +
            INITIAL_SHARES * market_price
        )




        alpha = 2.2
        # beta = 5
        k = 0.0004

        reward = (
            alpha * (current_wealth - previous_wealth)
            # + beta * (
            #     (current_wealth - previous_wealth)
            #     - (current_bnh_wealth - previous_bnh_wealth)
            # )
            - k * (
                rl_trader.shares
                - rl_trader.initial_shares
            )**6
        )

        next_state = rl_trader.discretize_state(
            rl_trader.get_state(
                price_history,
                rl_trader.initial_cash,
                rl_trader.initial_shares
            )
        )
        rl_trader.update_q_value(
            state,
            action,
            reward,
            next_state
        )






        previous_wealth = current_wealth
        previous_bnh_wealth = current_bnh_wealth






    # Episode finished

    epsilon *= 0.995
    epsilon = max(0.01, epsilon)

    q_table = rl_trader.q_table

    if episode % 50 == 0:
        print(
            f"\n{'='*50}\n"
            f"EPISODE : {episode}\n"
            f"PRICE    : {market_price:.2f}\n"
            f"WEALTH   : {current_wealth:.2f}\n"
            f"EPSILON  : {epsilon:.3f}\n"
            f"Q STATES : {len(q_table)}\n"
            f"{'='*50}"
        )
    

import pickle

with open("models/qtable_V5.3.pkl", "wb") as f:
    pickle.dump(q_table, f)

