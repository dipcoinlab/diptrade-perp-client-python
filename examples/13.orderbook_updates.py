####
## When ever the state of orderbook changes, an event is emitted by exchange.
## In this code example we open a socket connection and listen to orderbook update event
####
import sys, os
sys.path.append(os.getcwd() + "/src/")
import time
from example_env import TEST_NETWORK, required_env
from dipcoin_client import (
    DipcoinClient,
    Networks,
    MARKET_SYMBOLS,
    ORDER_SIDE,
    ORDER_TYPE,
    ORDER_STATUS,
    OrderSignatureRequest,
)
import asyncio

event_received = False


async def main():

    client = DipcoinClient(True, Networks[TEST_NETWORK], required_env("DIPCOIN_PRIVATE_KEY"), parentAddress=required_env("DIPCOIN_PARENT_ADDRESS"))
    await client.init(True)
    loop = asyncio.get_running_loop()
    orderbook_topic = f"perp/orderBook.{MARKET_SYMBOLS.ETH.value}"
    socket_closed = asyncio.Event()
    cancel_future = None

    def callback(event):
        global event_received
        print("Event data:", event)
        event_received = True

    def connection_callback(_socket):
        # This callback will be invoked as soon as the socket connection is established
        # subscribe to orderbook depth updates for ETH market
        status = client.ws_client.subscribe_orderbook_depth_streams_by_symbol(
            MARKET_SYMBOLS.ETH
        )
        print("Subscribed to ETH orderbook updates: {}".format(status))

        print("Listening to orderbook updates")

    def disconnection_callback(_socket):
        nonlocal cancel_future
        print("Sockets disconnected, performing actions...")
        if loop.is_closed():
            return
        cancel_future = asyncio.run_coroutine_threadsafe(
            client.cancel_all_orders(
                MARKET_SYMBOLS.ETH,
                [ORDER_STATUS.OPEN, ORDER_STATUS.PARTIAL_FILLED],
            ),
            loop,
        )
        loop.call_soon_threadsafe(socket_closed.set)


    # Register the orderbook callback before opening the socket.
    client.ws_client.listen(orderbook_topic, callback)

    print("Making socket connection to  exchange")
    client.ws_client.initialize_socket(
        on_open=connection_callback,
        on_close=disconnection_callback,
    )

    ######## Placing an Order ########



    # creates a MARKET order to be signed
    signature_request = OrderSignatureRequest(
        symbol=MARKET_SYMBOLS.ETH,
        leverage=10,
        price=1300,
        quantity=0.5,
        side=ORDER_SIDE.BUY,
        orderType=ORDER_TYPE.LIMIT
    )

    # create signed order
    signed_order = client.create_signed_order(signature_request)

    print("Placing a market order")
    # place signed order on orderbook
    resp = await client.post_signed_order(signed_order)
    print(resp)
    ###### Closing socket connections after 30 seconds #####
    timeout = 10
    end_time = time.time() + timeout
    while not event_received and time.time() < end_time:
        time.sleep(1)

    # # close socket connection
    print("Closing sockets!")
    client.ws_client.stop()

    try:
        await asyncio.wait_for(socket_closed.wait(), timeout=5)
    except asyncio.TimeoutError:
        print("WebSocket close callback was not received")

    if cancel_future is not None:
        print(await asyncio.wrap_future(cancel_future))
    await client.close_connections()


if __name__ == "__main__":
    ### make sure keep the loop initialization same 
    # as below to ensure closing the script after receiving 
    # completion of each callback on socket events ###  
    loop = asyncio.new_event_loop()
    loop.create_task(main())
    pending = asyncio.all_tasks(loop=loop)
    group = asyncio.gather(*pending)
    loop.run_until_complete(group)
    loop.close()
