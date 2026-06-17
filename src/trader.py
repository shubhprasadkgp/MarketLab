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

    def generate_order(
        self,
        market_price,
        order_id,
        price_history
    ):

        # 50% chance to do nothing
        if random.random() < 0.5:
            return None

        possible_actions = []

        if self.available_cash() >= market_price:
            possible_actions.append("BUY")

        if self.available_shares() > 0:
            possible_actions.append("SELL")

        if len(possible_actions) == 0:
            return None

        action = random.choice(possible_actions)

        price = round(
            market_price * random.uniform(0.95, 1.05),
            2
        )
        if action == "BUY":
            self.reserved_cash += price

        else:
            self.reserved_shares += 1

        return Order(
            order_id=order_id,
            trader_id=self.trader_id,
            action=action,
            price=price,
            quantity=1
        )

@dataclass
class MomentumTrader(Trader):

    lookback_days: int

    def generate_order(
        self,
        market_price,
        order_id,
        price_history
    ):

        if len(price_history) < self.lookback_days:
            return None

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


        # Upward momentum
        if (
            up_days > down_days
            and
            end_price > start_price
        ):

            if self.available_cash() < market_price:
                return None

            action = "BUY"

        # Downward momentum
        elif (
            down_days > up_days
            and
            end_price < start_price
        ):

            if self.available_shares() <= 0:
                return None

            action = "SELL"

        else:
            return None

       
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


        return Order(
            order_id=order_id,
            trader_id=self.trader_id,
            action=action,
            price=price,
            quantity=1
        )
        

@dataclass
class MeanReversionTrader(Trader):

    lookback_days: int
    threshold: float = 0.02

    def generate_order(
        self,
        market_price,
        order_id,
        price_history
    ):

        if len(price_history) < self.lookback_days:
            return None

        window = price_history[-self.lookback_days:]

        average_price = (
            sum(window)
            / len(window)
        )

        deviation = (market_price - average_price) / average_price

        # Overpriced -> SELL
        if deviation > self.threshold:

            if self.available_shares() == 0:
                return None

            action = "SELL"

        # Underpriced -> BUY
        elif deviation < -self.threshold:

            if self.available_cash() < market_price:
                return None

            action = "BUY"

        else:
            return None

        price = round(
            market_price * random.uniform(0.99, 1.01),
            2
        )

        return Order(
            order_id=order_id,
            trader_id=self.trader_id,
            action=action,
            price=price,
            quantity=1
        )
