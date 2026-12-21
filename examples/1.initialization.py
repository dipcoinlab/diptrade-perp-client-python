from example_env import TEST_NETWORK, required_env
from pprint import pprint
import asyncio

from dipcoin_client import DipcoinClient, Networks


async def main():
    # initialize client
    client = DipcoinClient(
        True,  # agree to terms and conditions
        Networks[TEST_NETWORK],  # network to connect with
        required_env("DIPCOIN_PRIVATE_KEY"),  # API wallet private key
        parentAddress=required_env("DIPCOIN_PARENT_ADDRESS"),
    )

    # Initializing client for the private key provided. The second argument api_token is optional
    await client.init(True)

    print("Account Address:", client.get_public_address())

    # gets user account data on-chain
    data = await client.get_user_account_data()
    pprint(data)

    await client.close_connections()


if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    loop.run_until_complete(main())
    loop.close()
