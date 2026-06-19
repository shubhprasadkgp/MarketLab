from dataclasses import dataclass, field
import random
from src.order import Order


@dataclass
class Trader:
    trader_id: str
    cash: float
    shares: int

    reserved_cash: float = field(default=0, init=False)
    reserved_shares: int = field(default=0, init=False)

    def available_cash(self):
        return self.cash - self.reserved_cash

    def available_shares(self):
        return self.shares - self.reserved_shares

@dataclass
class RandomTrader(Trader):

    def generate_orders(
        self,
        market_price,
        price_history
    ):

        # 50% chance to do nothing
        if random.random() < 0.3:
            return []

        possible_actions = []

        if self.available_cash() >= market_price:
            possible_actions.append("BUY")

        if self.available_shares() > 0:
            possible_actions.append("SELL")

        if len(possible_actions) == 0:
            return []

        action = random.choice(possible_actions)
        
        delta = 0.02

        price = round(
            market_price * random.uniform(1 - delta, 1 + delta),
            2
        )
        if action == "BUY":
            self.reserved_cash += price

        else:
            self.reserved_shares += 1

        return [
            Order(
                order_id=0,
                trader_id=self.trader_id,
                action=action,
                price=price,
                quantity=1
            )
        ]

@dataclass
class MomentumTrader(Trader):

    lookback_days: int

    def generate_orders(
        self,
        market_price,
        price_history
    ):
    
        if len(price_history) < self.lookback_days:
            window = price_history
        else:
            window = price_history[-self.lookback_days:]

        up_days = 0
        down_days = 0

        for i in range(1, len(window)):

            if window[i] > window[i - 1]:
                up_days += 1

            elif window[i] < window[i - 1]:
                down_days += 1

        start_price = window[0]
        end_price = window[-1]

        trend_strength = (
            (end_price - start_price)
            / start_price
        )
        Threshold = 0.003
        # Upward momentum
        if (
            up_days > down_days
            and end_price > start_price
            and trend_strength > Threshold
        ):

            if self.available_cash() < market_price:
                return []

            action = "BUY"

        # Downward momentum
        elif (
            down_days > up_days
            and
            end_price < start_price
            and trend_strength < -Threshold
        ):

            if self.available_shares() <= 0:
                return []

            action = "SELL"

        else:
            return []

       
        price = round(
            market_price * random.uniform(0.99, 1.01),
            2
        )
        # print(
        #     f"--> {self.trader_id}: "
        #     f"{window} "
        #     f"up={up_days} "
        #     f"down={down_days} "
        #     f"action={action}"
        # )

        if action == "BUY":
            self.reserved_cash += price

        else:
            self.reserved_shares += 1


        return [
            Order(
                order_id=0,
                trader_id=self.trader_id,
                action=action,
                price=price,
                quantity=1
            )
        ]
        

@dataclass
class MeanReversionTrader(Trader):

    lookback_days: int
    threshold: float = 0.005

    def generate_orders(
        self,
        market_price,
        price_history
    ):
        window = []
        if len(price_history) < self.lookback_days:
            window = price_history

        else: 
            window = price_history[-self.lookback_days:]

        average_price = (
            sum(window)
            / len(window)
        )

        deviation = (market_price - average_price) / average_price

        # Overpriced -> SELL
        if deviation > self.threshold:

            if self.available_shares() == 0:
                return []

            action = "SELL"

        # Underpriced -> BUY
        elif deviation < -self.threshold:

            if self.available_cash() < market_price:
                return []

            action = "BUY"

        else:
            return []

        price = round(
            market_price * random.uniform(0.995, 1.005),
            2
        )

        if action == "BUY":
            self.reserved_cash += price
        else:
            self.reserved_shares += 1

        return [
            Order(
                order_id=0,
                trader_id=self.trader_id,
                action=action,
                price=price,
                quantity=1
            )
        ]

@dataclass
class MarketMakerTrader(Trader):

    spread: float

    def generate_orders(
        self,
        market_price,
        price_history
    ):

        orders = []
        inventory = self.shares - 5
        inventory_adjustment = inventory*0.001

        buy_price = round(
            market_price * (1 - self.spread - inventory_adjustment),
            2
        )

        sell_price = round(
            market_price * (1 + self.spread - inventory_adjustment),
            2
        )

        if self.available_cash() >= buy_price:

            self.reserved_cash += buy_price

            orders.append(
                Order(
                    order_id=0,
                    trader_id=self.trader_id,
                    action="BUY",
                    price=buy_price,
                    quantity=1
                )
            )

        if self.available_shares() > 0:

            self.reserved_shares += 1

            orders.append(
                Order(
                    order_id=0,
                    trader_id=self.trader_id,
                    action="SELL",
                    price=sell_price,
                    quantity=1
                )
            )

        return orders