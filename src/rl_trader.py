from src.trader import Trader
from src.order import Order

import random


class RLTrader(Trader):

    def __init__(
        self,
        trader_id,
        cash,
        shares
    ):
        super().__init__(
            trader_id,
            cash,
            shares
        )
        self.q_table = {}

        self.epsilon = 1.0
        self.alpha = 0.1
        self.gamma = 0.9
        self.initial_cash = cash
        self.initial_shares = shares

    def get_state(
        self,
        price_history,
        initial_cash,
        initial_shares
    ):

        if len(price_history) < 2:
            return_1d = 0
        else:
            return_1d = (
                price_history[-1] -
                price_history[-2]
            ) / price_history[-2]

        lookback = min(5, len(price_history) - 1)

        if lookback == 0:
            return_5d = 0
        else:
            return_5d = (
                price_history[-1] -
                price_history[-1 - lookback]
            ) / price_history[-1 - lookback]

        cash_ratio = self.cash / initial_cash
        share_ratio = self.shares / initial_shares

        return (
            return_1d,
            return_5d,
            cash_ratio,
            share_ratio
        )

    def discretize_state(
        self,
        state
    ):

        return_1d, return_5d, cash_ratio, share_ratio = state

        def bucket_return(x):

            if x < -0.005:
                return 0

            elif x > 0.005:
                return 2

            return 1

        def bucket_ratio(x):

            if x < 0.75:
                return 0

            elif x > 1.25:
                return 2

            return 1

        return (
            bucket_return(return_1d),
            bucket_return(return_5d),
            bucket_ratio(cash_ratio),
            bucket_ratio(share_ratio)
        )
    
    def get_q_value(
        self,
        state,
        action
    ):
        key = (state, action)

        if key not in self.q_table:
            self.q_table[key] = 0

        return self.q_table[key]
    
    def set_q_value(
        self,
        state,
        action,
        value
    ):
        self.q_table[(state, action)] = value

    def choose_action(
        self,
        state
    ):

        if random.random() < self.epsilon:

            return random.randint(0, 2)

        best_action = 0
        best_q = self.get_q_value(
            state,
            0
        )

        for action in [1, 2]:

            q = self.get_q_value(
                state,
                action
            )

            if q > best_q:

                best_q = q
                best_action = action

        return best_action
    
    def update_q_value(
        self,
        state,
        action,
        reward,
        next_state
    ):

        current_q = self.get_q_value(
            state,
            action
        )

        best_next_q = max(
            self.get_q_value(next_state, 0),
            self.get_q_value(next_state, 1),
            self.get_q_value(next_state, 2)
        )

        new_q = current_q + self.alpha * (
            reward
            + self.gamma * best_next_q
            - current_q
        )

        self.set_q_value(
            state,
            action,
            new_q
        )

    def generate_orders(
        self,
        market_price,
        price_history
    ):
        state = self.discretize_state(
            self.get_state(
                price_history,
                self.initial_cash,
                self.initial_shares
            )
        )
        action = self.choose_action(state)

        

        if action == 0:
            return []
        
        price = round(market_price*random.uniform(0.995, 1.005), 2)
        
        if action == 1:
            if self.available_cash() < market_price:
                return []
            self.reserved_cash += price

            return [
                Order(
                    order_id = 0,
                    trader_id = self.trader_id,
                    action = "BUY",
                    price = price,
                    quantity = 1
                )
            ]

        if action == 2:
            if self.available_shares() <= 0:
                return[]
            self.reserved_shares += 1

            return [
                Order(
                    order_id = 0,
                    trader_id = self.trader_id,
                    action = "SELL",
                    price = price,
                    quantity = 1
                )
            ]
        

