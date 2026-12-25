"""Check the epoch in locally signed AMD-PERP plans."""

import secrets
import unittest

from dipcoin_client import DipcoinClient, Networks, ORDER_SIDE, ORDER_TYPE


class PlanMarketEpochTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.client = DipcoinClient(True, Networks["SUI_STAGING"], secrets.token_hex(32))
        self.addAsyncCleanup(self.client.close_connections)
        self.client.contracts.update_market_info([
            {"symbol": "AMD-PERP", "perpId": "offline-market", "marketEpoch": 1}
        ])

    def test_cached_epoch(self):
        """AMD-PERP epoch 1: signing uses 1 when the caller omits the epoch."""
        signed = self.client.create_signed_reduce_only_plan_order(
            "AMD-PERP", ORDER_SIDE.SELL, ORDER_TYPE.LIMIT, order_price=2, quantity=1, leverage=1
        )
        self.assertEqual(signed["marketEpoch"], 1)

    def test_explicit_zero(self):
        """AMD-PERP epoch 1: explicitly passing 0 signs the stale value 0."""
        signed = self.client.create_signed_reduce_only_plan_order(
            "AMD-PERP", ORDER_SIDE.SELL, ORDER_TYPE.MARKET, order_price=0, quantity=1, leverage=1,
            market_epoch=0,
        )
        self.assertEqual(signed["marketEpoch"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
