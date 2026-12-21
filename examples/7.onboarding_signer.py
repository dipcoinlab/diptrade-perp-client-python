from example_env import TEST_NETWORK, required_env
from pprint import pprint
import asyncio
from dipcoin_client import DipcoinClient, Networks


async def main():
    client = DipcoinClient(
        True,  # agree to terms and conditions
        Networks[TEST_NETWORK],  # network to connect i.e. SUI_STAGING or SUI_PROD
        required_env("DIPCOIN_PRIVATE_KEY"),  # API wallet private key
        parentAddress=required_env("DIPCOIN_PARENT_ADDRESS"),
    )

    await client.init(True)
    signature = await client.onboard_user()
    pprint("User onboarding Signature:")
    pprint(signature)

    await client.close_connections()


if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    loop.run_until_complete(main())
    loop.close()
