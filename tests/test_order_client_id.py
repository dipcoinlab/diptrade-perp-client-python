import unittest
from unittest.mock import AsyncMock, patch

from dipcoin_client import DipcoinClient, MARKET_SYMBOLS, Networks, ORDER_SIDE, ORDER_TYPE


class OrderClientIdTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.client = DipcoinClient(True, Networks["SUI_STAGING"])
        self.addAsyncCleanup(self.client.close_connections)
        self.client.contracts.update_market_info([{"symbol": "ETH-PERP", "perpId": "market"}])
        self.client.order_signer.sign_order_with_wallet = lambda *args: "signature"
        self.client._auth_post = AsyncMock()
        self.client._auth_get = AsyncMock(return_value={"code": 200, "data": {"data": []}})
        self.order = {
            "symbol": MARKET_SYMBOLS.ETH,
            "side": ORDER_SIDE.BUY,
            "orderType": ORDER_TYPE.LIMIT,
            "leverage": 1,
            "price": 1,
            "quantity": 1,
        }

    async def test_submit_and_query_use_identical_ids(self):
        for client_id in ("desk-42", "a" * 36, "dipcoin-v3-client-python:abc"):
            with self.subTest(client_id=client_id):
                signed = self.client.create_signed_order({**self.order, "clientId": client_id})
                self.assertEqual(signed["clientId"], client_id)
                await self.client.post_signed_order(signed)
                self.assertEqual(self.client._auth_post.await_args.args[1]["clientId"], client_id)
                await self.client.get_orders({"clientId": client_id})
                self.assertEqual(self.client._auth_get.await_args.args[1]["clientId"], client_id)

    async def test_generated_ids_can_be_queried_before_or_after_submission(self):
        with patch("dipcoin_client.client.time.time_ns", return_value=1798000000123000000), patch(
            "dipcoin_client.client.secrets.token_urlsafe", side_effect=["A-_0", "Xy12"]
        ) as random_suffix:
            first = self.client.create_signed_order(self.order)
            second = self.client.create_signed_order({**self.order, "clientId": ""})

        self.assertEqual(first["clientId"], "diptrade-v4-python:1798000000123A-_0")
        self.assertEqual(second["clientId"], "diptrade-v4-python:1798000000123Xy12")
        self.assertEqual(len(first["clientId"]), 36)
        random_suffix.assert_called_with(3)
        for signed in (first, second):
            client_id = signed["clientId"]
            await self.client.post_signed_order(signed)
            self.assertEqual(self.client._auth_post.await_args.args[1]["clientId"], client_id)
            await self.client.get_orders({"clientId": client_id})
            self.assertEqual(self.client._auth_get.await_args.args[1]["clientId"], client_id)

    async def test_older_signed_order_retains_generated_id_after_timeout(self):
        signed = self.client.create_signed_order(self.order)
        del signed["clientId"]
        self.client._auth_post.side_effect = [TimeoutError(), {"code": 200}]
        with self.assertRaises(TimeoutError):
            await self.client.post_signed_order(signed)
        client_id = signed["clientId"]
        self.assertRegex(client_id, r"^diptrade-v4-python:[0-9]{13}[A-Za-z0-9_-]{4}$")
        await self.client.post_signed_order(signed.copy())
        self.assertEqual([call.args[1]["clientId"] for call in self.client._auth_post.await_args_list],
                         [client_id, client_id])

    async def test_reusing_filters_with_string_or_enum_symbol(self):
        for symbol in ("ETH-PERP", MARKET_SYMBOLS.ETH):
            with self.subTest(symbol=symbol):
                filters = {"symbol": symbol, "clientId": "desk-42"}
                for _ in range(2):
                    await self.client.get_orders(filters)
                    self.client._auth_get.assert_awaited_with(
                        "/api/perp-trade-api/curr-info/orders",
                        {"symbol": "ETH-PERP", "clientId": "desk-42", "parentAddress": self.client.parentAddress},
                    )
                self.assertEqual(filters, {"symbol": symbol, "clientId": "desk-42"})

    async def test_id_set_on_signed_order(self):
        signed = self.client.create_signed_order(self.order)
        signed["clientId"] = "from-signed-order"
        await self.client.post_signed_order(signed)
        self.assertEqual(self.client._auth_post.await_args.args[1]["clientId"], "from-signed-order")
