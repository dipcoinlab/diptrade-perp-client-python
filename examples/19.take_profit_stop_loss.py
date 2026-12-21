"""Create and optionally submit separate take-profit and stop-loss plans."""

import asyncio
from pprint import pprint

from example_env import TEST_NETWORK, required_env
from dipcoin_client import (
    DipcoinClient,
    MARKET_SYMBOLS,
    Networks,
    ORDER_SIDE,
    ORDER_TYPE,
)


# Edit these values before submitting plans for a different market or strategy.
SYMBOL = MARKET_SYMBOLS.ETH
TP_TRIGGER_PRICE = 1600.0
TP_ORDER_PRICE = 1600.0
SL_TRIGGER_PRICE = 1400.0
# MARKET plans must use order_price=0. The trigger price still controls when
# the plan is activated.
SL_ORDER_PRICE = 0.0
TPSL_TYPE = "normal"
TRIGGER_WAY = "oracle"

# The example submits both plans, displays them in get_orders, and cancels the
# hashes created during this run. Set this to False to use read-only mode.
SUBMIT_PLANS = True
CANCEL_CREATED_PLANS = True


def _position_rows(response):
    data = response.get("data", []) if isinstance(response, dict) else []
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get("data"), list):
        return data["data"]
    return []


def _find_open_position(response):
    for position in _position_rows(response):
        if str(position.get("symbol")) != SYMBOL.value:
            continue
        quantity = float(position.get("quantity") or position.get("openQty") or 0)
        if quantity > 0:
            return position, quantity
    return None, 0.0


def _close_side(position):
    side = str(position.get("side", "")).upper()
    if side in {"LONG", "BUY"}:
        return ORDER_SIDE.SELL
    if side in {"SHORT", "SELL"}:
        return ORDER_SIDE.BUY
    raise ValueError(f"Unsupported position side: {position.get('side')!r}")


def _position_leverage(position):
    for key in ("leverage", "selectedLeverage", "positionSelectedLeverage"):
        value = position.get(key)
        if value not in (None, "", 0, "0"):
            return float(value)
    raise ValueError("The position response does not contain a leverage field")


def _order_rows(response):
    data = response.get("data", []) if isinstance(response, dict) else []
    if isinstance(data, dict):
        data = data.get("data", [])
    return data if isinstance(data, list) else []


def _new_plan_orders(response, existing_hashes):
    plan_types = {"takeProfit", "stopLoss"}
    return [
        order
        for order in _order_rows(response)
        if order.get("planOrderType") in plan_types
        and order.get("hash") not in existing_hashes
    ]


async def main():
    parent_address = required_env("DIPCOIN_PARENT_ADDRESS")
    client = DipcoinClient(
        True,
        Networks[TEST_NETWORK],
        required_env("DIPCOIN_PRIVATE_KEY"),
        parentAddress=parent_address,
    )
    baseline_order_hashes = set()
    submitted_any_plan = False

    try:
        await client.init(True)

        orders_before = await client.get_orders({"symbol": SYMBOL})
        baseline_order_hashes = {
            order.get("hash")
            for order in _order_rows(orders_before)
            if order.get("hash")
        }

        position_response = await client.get_user_position({"symbol": SYMBOL})
        position, quantity = _find_open_position(position_response)
        if position is None:
            print(f"No open {SYMBOL.value} position was found")
            return

        position_id = position.get("positionId", position.get("id"))
        if position_id is None:
            raise ValueError("The position response does not contain positionId or id")

        close_side = _close_side(position)
        leverage = _position_leverage(position)
        print("Current position:")
        pprint(position)
        print(
            "Plan parameters:",
            {
                "position_id": position_id,
                "quantity": quantity,
                "leverage": leverage,
                "close_side": close_side.value,
                "tpsl_type": TPSL_TYPE,
                "trigger_way": TRIGGER_WAY,
            },
        )

        if SUBMIT_PLANS:
            # TP and SL are separate SDK calls. Each call signs its own
            # reduce-only close order and submits one plan request.
            take_profit_response = await client.set_take_profit_plan(
                SYMBOL,
                close_side,
                TP_TRIGGER_PRICE,
                TP_ORDER_PRICE,
                quantity,
                leverage,
                order_type=ORDER_TYPE.LIMIT,
                tpsl_type=TPSL_TYPE,
                trigger_way=TRIGGER_WAY,
            )
            submitted_any_plan = True
            print("Take-profit response:")
            pprint(take_profit_response)

            stop_loss_response = await client.set_stop_loss_plan(
                SYMBOL,
                close_side,
                SL_TRIGGER_PRICE,
                SL_ORDER_PRICE,
                quantity,
                leverage,
                order_type=ORDER_TYPE.MARKET,
                tpsl_type=TPSL_TYPE,
                trigger_way=TRIGGER_WAY,
            )
            print("Stop-loss response:")
            pprint(stop_loss_response)
        else:
            print("SUBMIT_PLANS=False, so no TP/SL plan was submitted")

        current_orders = await client.get_orders({"symbol": SYMBOL})
        print("Current orders, including TP/SL plan orders:")
        pprint(current_orders)

        new_plans = _new_plan_orders(current_orders, baseline_order_hashes)
        print("New TP/SL plans created by this run:")
        pprint(new_plans)

        plans = await client.get_position_tpsl_plans(
            position_id,
            TPSL_TYPE,
            parent_address=parent_address,
        )
        print("Existing TP/SL plans:")
        pprint(plans)
    finally:
        try:
            if submitted_any_plan and CANCEL_CREATED_PLANS:
                orders_for_cleanup = await client.get_orders({"symbol": SYMBOL})
                created_hashes = [
                    order["hash"]
                    for order in _new_plan_orders(
                        orders_for_cleanup,
                        baseline_order_hashes,
                    )
                    if order.get("hash")
                ]
                if created_hashes:
                    cancel_request = client.create_signed_cancel_orders(
                        SYMBOL,
                        created_hashes,
                        parentAddress=parent_address,
                    )
                    cancel_response = await client.post_cancel_order(cancel_request)
                    print("Cancel response for plans created by this run:")
                    pprint(cancel_response)
                    await asyncio.sleep(1)
                    print("Orders after cancellation:")
                    pprint(await client.get_orders({"symbol": SYMBOL}))
                else:
                    print("No newly created TP/SL plans need cancellation")
        finally:
            await client.close_connections()


if __name__ == "__main__":
    asyncio.run(main())
