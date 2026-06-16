from dataclasses import dataclass
import random
from src.order import Order

@dataclass
class Trader:
    trader_id: str
    trader_type: str
    cash: float
    shares: int

    def generate_order(self, market_price, order_id):

        # 40% chance to do nothing
        if random.random() < 0.4:
            return None

        possible_actions = []

        if self.cash >= market_price:
            possible_actions.append("BUY")

        if self.shares > 0:
            possible_actions.append("SELL")

        if len(possible_actions) == 0:
            return None

        action = random.choice(possible_actions)

        price = round(
            market_price * random.uniform(0.9, 1.1),
            2
        )

        return Order(
            order_id=order_id,
            trader_id=self.trader_id,
            action=action,
            price=price,
            quantity=1
        )