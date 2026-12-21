from pprint import pprint
import asyncio
from example_env import TEST_NETWORK, required_env
from dipcoin_client import DipcoinClient, Networks, MARKET_SYMBOLS


async def main():
    client = DipcoinClient(
        True,  # agree to terms and conditions
        Networks[TEST_NETWORK],  # network to connect with
        required_env("DIPCOIN_PRIVATE_KEY"),  # API wallet private key
        parentAddress=required_env("DIPCOIN_PARENT_ADDRESS"),
    )

    # initialize the client
    # on boards user on . Must be set to true for first time use
    await client.init(True)

    # gets user account data on  exchange
    data = await client.get_user_account_data()
    pprint(data)

    position = await client.get_user_position({"symbol": MARKET_SYMBOLS.SUI})
    pprint(position)  # returns {} when user has no position



    await client.close_connections()


if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    loop.run_until_complete(main())
    loop.close()
