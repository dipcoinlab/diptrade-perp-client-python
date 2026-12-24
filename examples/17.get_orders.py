"""Read a page of current orders for the configured account."""

import argparse
import asyncio
from pprint import pprint

from dipcoin_client import DipcoinClient, Networks
from example_env import TEST_NETWORK, required_env


async def main(client_id, symbol):
    client = DipcoinClient(
        True,
        Networks[TEST_NETWORK],
        required_env("DIPCOIN_PRIVATE_KEY"),
        parentAddress=required_env("DIPCOIN_PARENT_ADDRESS"),
    )
    query = {}
    if symbol:
        query["symbol"] = symbol
    if client_id:
        query["clientId"] = client_id
    if not query:
        query["symbol"] = "ETH-PERP"

    try:
        await client.init(True)
        response = await client.get_orders(query)
        if response["code"] != 200:
            raise RuntimeError(f"Current orders query failed: {response.get('message')}")
        pprint(response["data"])
    finally:
        await client.close_connections()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client-id", help="Full clientId used when the order was submitted")
    parser.add_argument("--symbol", help="Optional market symbol. Defaults to ETH-PERP when no filters are given")
    args = parser.parse_args()
    asyncio.run(main(args.client_id, args.symbol))
