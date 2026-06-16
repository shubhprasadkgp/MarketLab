from dataclasses import dataclass

@dataclass
class Trader:
    trader_id: str
    trader_type: str
    cash: float
    shares: int