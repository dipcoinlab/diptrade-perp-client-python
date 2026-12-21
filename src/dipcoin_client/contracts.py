from .enumerations import MARKET_SYMBOLS
from .util import symbol_value


class Contracts:
    """Cache exchange market metadata used by signing and relayer requests."""

    def __init__(self, network=None):
        # Keep the network argument for compatibility with existing client setup.
        self.contract_info = {}

    def set_contract_addresses(self, contracts_info):
        self.contract_info = self._market_info_by_symbol(contracts_info)

    def update_market_info(self, market_info):
        """Merge exchange-info records without dropping other cached markets."""
        self.contract_info.update(self._market_info_by_symbol(market_info))

    @staticmethod
    def _market_info_by_symbol(market_info):
        records = market_info.get("data", market_info) if isinstance(market_info, dict) else market_info
        if isinstance(records, dict):
            records = [records] if "symbol" in records else records.values()
        return {
            record["symbol"]: record
            for record in records
            if isinstance(record, dict) and "symbol" in record
        }

    def get_perpetual_id(self, market: MARKET_SYMBOLS):
        symbol = symbol_value(market)
        if symbol not in self.contract_info:
            raise KeyError(f"market {symbol} not found; call init() or get_exchange_info() first")
        return self.contract_info[symbol]["perpId"]

    def get_market_epoch(self, market: MARKET_SYMBOLS) -> int:
        symbol = symbol_value(market)
        if symbol not in self.contract_info:
            raise KeyError(f"market {symbol} not found; call init() or get_exchange_info() first")
        market_info = self.contract_info[symbol]
        for key in ("marketEpoch", "market_epoch", "epoch"):
            if key in market_info and market_info[key] is not None:
                return int(market_info[key])
        return 0
