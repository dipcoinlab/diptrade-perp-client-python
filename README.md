# DipTrade Python SDK

DipTrade maintains the `dipcoin-client` package for perpetual futures trading and market data. To verify a release, open the file details on PyPI and check that its provenance names the company repository and the `publish_to_pypi.yml` workflow. [Official repository](https://github.com/dipcoinlab/diptrade-perp-client-python) · [PyPI package](https://pypi.org/project/dipcoin-client/)

## What's New in 1.4.2

- Take-profit and stop-loss plan signing reads the cached market epoch when `market_epoch` is omitted, while preserving explicit overrides.

## What's New in 1.4.1

- For ordinary orders, use the same `clientId` for submission and lookup. If omitted or empty, the SDK generates one and returns it in the signed order.

## What's New in 1.4.0

- Added Solana wallet support for onboarding plus v3 order and plan-order signing.
- Added Ethereum, Arbitrum, Optimism, Base, and Polygon wallet support with
  protocol-chain-aware authorization and v3 signing.
- Sui wallets remain supported; order and plan-order signing now defaults to v3.
- Added relayer-based margin adjustment for Sui, Solana, and EVM wallets.
- Added a fixed-point helper for estimating maximum removable margin.
- Humanized known 10^18-scaled numeric fields in both REST responses and websocket market/user payloads.
- Trading workflows use the Diptrade API and relayer, without direct Sui chain access.
- REST and WebSocket connections verify TLS certificates by default.
- JWT onboarding signs `diptrade.com` together with a Unix millisecond timestamp.
- Examples use an API wallet private key with the main wallet address as `parentAddress`.

## Requirements

- Python 3.8 - 3.12 (recommended: Python 3.11)
- No Rust toolchain, Sui CLI, or local Sui PTB builder is required for the default client.

## Installation

### 1. Create Virtual Environment (Recommended)

```bash
python3.11 -m venv venv
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows
```

### 2. Install Package

```bash
pip install --upgrade pip
pip install dipcoin-client
```

After installation, import the client from your own Python script:

For routine API use, create an API wallet from the API management page in the
official Diptrade website, then use its private key for signing and pass your
main wallet address as `parentAddress`. Avoid using your main wallet's private
key directly; the SDK supports it, but it gives the client broader authority.

```python
import asyncio
from dipcoin_client import DipcoinClient, Networks


async def main():
    client = DipcoinClient(
        True,
        Networks["SUI_STAGING"],
        "your_api_wallet_private_key",
        parentAddress="0x...your_main_wallet_address...",
    )
    try:
        await client.init(True)
        print("Wallet address:", client.get_public_address())
        print(await client.get_user_account_data())
    finally:
        await client.close_connections()


asyncio.run(main())
```

To run the examples, clone the official repository and install that checkout so the SDK and examples match.

```bash
git clone https://github.com/dipcoinlab/diptrade-perp-client-python.git
cd diptrade-perp-client-python
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install .
cp examples/.env.example examples/.env
# Fill in the API wallet private key and main wallet address, then run a read-only query.
source examples/.env
python examples/17.get_orders.py
```

Example 17 displays the first page of current ETH-PERP orders by default. With the 1.4.1 source and package, run `python examples/17.get_orders.py --client-id "my-order-001"` to look up that ID across markets. Add `--symbol ETH-PERP` to limit the result to one market.

For local development from this repository:

```bash
pip install -e .
```

This installs the project and direct dependencies in editable mode, so code changes take effect immediately without reinstalling.

## PyCharm Configuration

To enable proper code navigation and autocomplete in PyCharm:

1. **Mark Directories as Sources Root**:
   - Right-click on `src` directory → `Mark Directory as` → `Sources Root`
   - Right-click on `examples` directory → `Mark Directory as` → `Sources Root`

2. **Configure Python Interpreter**:
   - Go to `File` → `Settings` (Windows/Linux) or `PyCharm` → `Preferences` (macOS)
   - Navigate to `Project` → `Python Interpreter`
   - Ensure Python 3.8-3.12 is selected
   - Add project path: Click gear icon → `Show All` → Select interpreter → Click folder icon
   - Add to `Interpreter Paths`: `<project_root>/src`

3. **Invalidate Caches** (if needed):
   - `File` → `Invalidate Caches and Restart`

## Usage

### Configuration

Examples read their settings from environment variables. Copy the template,
fill in the credentials required by the example, then load it into the shell:

```bash
cp examples/.env.example examples/.env
# Edit examples/.env
source examples/.env
```

Generate an API wallet in the official Diptrade website's API management page.
Use its private key as `DIPCOIN_PRIVATE_KEY` and the main wallet address as
`DIPCOIN_PARENT_ADDRESS` for test-environment examples. Use the production API
wallet's private key and parent address as `DIPCOIN_PROD_PRIVATE_KEY` and
`DIPCOIN_PROD_PARENT_ADDRESS` for production examples. Do not use the main
wallet's private key for routine API access. Treat API wallet private keys as
secrets and never commit `examples/.env`.

The environment variables used by the examples are grouped below.

- Sui test examples use `DIPCOIN_PRIVATE_KEY`, `DIPCOIN_PARENT_ADDRESS`, and
  `DIPCOIN_TEST_NETWORK`. The test network defaults to `SUI_STAGING`.
- The production WebSocket and grid examples use
  `DIPCOIN_PROD_PRIVATE_KEY`, `DIPCOIN_PROD_PARENT_ADDRESS`, and
  `DIPCOIN_MAIN_NETWORK`. The main network defaults to `SUI_PROD`.
- Solana examples `21` and `22` require
  `DIPCOIN_SOLANA_PARENT_ADDRESS`, `DIPCOIN_SOLANA_API_ADDRESS`, and
  `DIPCOIN_SOLANA_API_PRIVATE_KEY`.
- The Ethereum example `23` requires `DIPCOIN_ETH_PARENT_ADDRESS`,
  `DIPCOIN_ETH_API_ADDRESS`, and `DIPCOIN_ETH_API_PRIVATE_KEY`.
- The margin example `6` keeps its operation parameters near the top of the
  example file. Edit those values directly before running it.

The local `examples/.env` is ignored by Git. The shared example loader is
`examples/example_env.py`.

### Run Examples

```bash
cp examples/.env.example examples/.env
# Edit examples/.env, then:
source examples/.env
python examples/1.initialization.py
```

### Basic Usage

```python
from dipcoin_client import DipcoinClient, Networks
import asyncio

async def main():
    client = DipcoinClient(
        True,  # Agree to terms and conditions
        Networks["SUI_STAGING"],
        "your_api_wallet_private_key",
        parentAddress="0x...your_main_wallet_address...",
    )
    try:
        await client.init(True)
        print("API wallet address:", client.get_public_address())
        print(await client.get_user_account_data())
    finally:
        await client.close_connections()

if __name__ == "__main__":
    asyncio.run(main())
```

By default, the client decodes the JWT `exp` claim before authenticated REST requests and re-onboards automatically when the token will expire within 10 minutes. It does not retry failed requests after a `401`, so long-running programs should still handle expired-token or authorization errors returned by the API.

### TLS certificate verification

REST and WebSocket connections verify the server certificate by default. The
SDK includes the `certifi` public CA bundle internally, so normal installations
do not need a separate Diptrade certificate or a `ca_bundle` argument.

For local development against a self-signed test server, you can explicitly
disable verification when creating the client:

```python
client = DipcoinClient(
    True,
    Networks["SUI_STAGING"],
    "your_api_wallet_private_key",
    tls_verify=False,
)
```

The SDK emits a runtime warning when verification is disabled. Do not use
`tls_verify=False` for production trading or on an untrusted network. If a
normal Diptrade connection reports a certificate verification error, update the
package and its dependencies before considering a local certificate or proxy
configuration issue.

```python
client = DipcoinClient(
    True,
    Networks["SUI_STAGING"],
    "your_api_wallet_private_key",
    parentAddress="0x...your_main_wallet_address...",
    auto_reauth=True,  # default
    token_refresh_margin_seconds=600,  # default: 10 minutes
)
```

### EVM and Solana wallets

EVM wallets use the same EIP-191 `personal_sign` implementation and signature
scheme (`4`) on every supported EVM chain. The protocol chain identity is
separate from the signature scheme:

| `wallet_type` | Diptrade protocol chain ID | Signed creator prefix |
| --- | ---: | --- |
| `eth` / `ethereum` / `evm` | 1 | `Ethereum:` |
| `arbitrum` | 3 | `Arbitrum:` |
| `optimism` | 4 | `Optimism:` |
| `base` | 5 | `Base:` |
| `polygon` | 6 | `Polygon:` |

These are Diptrade protocol chain IDs, not EIP-155/RPC chain IDs. For example,
use `3` for Arbitrum rather than `42161`, and `5` for Base rather than `8453`.
The client sends the selected protocol chain ID to `/api/authorize`; the gateway
stores it in the JWT and injects `X-Wallet-Chain-Id` into downstream requests.

```python
client = DipcoinClient(
    True,
    Networks["SUI_STAGING"],
    "0x...api_wallet_private_key",
    wallet_type="arbitrum",
    parentAddress="0x...your_main_wallet_address...",
)
await client.init(True)
```

For configuration-driven integrations, keep `wallet_type="eth"` and pass the
protocol chain separately:

```python
from dipcoin_client import ARBITRUM_CHAIN_ID

client = DipcoinClient(
    True,
    Networks["SUI_STAGING"],
    "0x...api_wallet_private_key",
    wallet_type="eth",
    protocol_chain_id=ARBITRUM_CHAIN_ID,
    parentAddress="0x...your_main_wallet_address...",
)
```

Use `wallet_type="solana"` for Solana onboarding and v3 order, cancel, and
plan-order signatures.

Solana accepts a 32-byte seed or 64-byte keypair encoded as hex, base64, base58, or a JSON byte array.

Order and plan-order signatures default to `payloadVersion=3`. The client reads `marketEpoch` from exchange info during `init()` and falls back to `0` only when the market does not expose it yet. In a long-running process, refresh the market cache before signing when its 60-second TTL has elapsed:

```python
await client.refresh_market_info_if_stale()
signed_order = client.create_signed_order(order_request)
```

The refresh interval can be changed with `market_info_cache_ttl_seconds` when creating `DipcoinClient`. `get_exchange_info()` also updates the signing cache with the data it fetches. Pass `payloadVersion` or `marketEpoch` only when you need to override those defaults for a specific request.

### Find a current order by clientId

In 1.4.1, set `order_request["clientId"]` to your own ID, or omit it to generate one. The generated ID contains `diptrade-v4-python:`, the 13-digit Unix millisecond timestamp and four random URL-safe characters. The suffix helps distinguish orders created in the same millisecond. The label is independent of the order signing version.

```python
signed_order = client.create_signed_order(order_request)
client_id = signed_order["clientId"]
print("Order lookup ID:", client_id, flush=True)
submission = await client.post_signed_order(signed_order)
if submission["code"] == 200:
    current = await client.get_orders({"clientId": client_id})
```

Save the ID before submission. If submission times out, query current orders and check order history before deciding whether to retry. Submitting the same signed order reuses its ID. The exchange can accept multiple orders with the same ID.

For orders placed with PyPI version 1.4.0, query the complete stored ID. For example, setting `signed_order["clientId"] = "abcd1234"` before submission stored `dipcoin-v3-client-python:abcd1234`. In 1.4.0, an ID set only on the input to `create_signed_order` was discarded. Orders submitted without an ID in 1.4.0 used the shared label `dipcoin-v3-client-python:`. Use the order hash to identify an individual order in that case.

### Wallet credentials (mnemonic or private key)

For API usage, prefer an API wallet created from the API management page in the
official Diptrade website. Pass that wallet's private key to the client and the
main wallet address as `parentAddress`. `DipcoinClient` also accepts these
credential formats when direct wallet signing is intentionally needed:

- **BIP39 mnemonic** — space-separated phrase (typically 12 or 24 words). The client detects a mnemonic heuristically (word count and alphabetic words).
- **Sui private key export** — any of:
  - 64 hex characters (optional `0x` prefix)
  - Standard or URL-safe **base64** (32 bytes, or 33 bytes with a leading `0x00` byte)
  - **`suiprivkey1...`** Bech32 string (SIP-15), as exported by Sui tooling

The derived address and signing path match Sui’s Ed25519 wallet behavior (including correct address derivation from `scheme || public key`).

### Sub-accounts and `parentAddress`

Some setups use a **sub-account** key that only has trading/API permissions, while the **main wallet** remains the parent on-chain identity.

- When you authenticate with the **sub-account** key, pass the **main wallet address** as `parentAddress` in `DipcoinClient(...)`.
- For Solana, both the sub-account and `parentAddress` are Solana addresses. The JWT is issued for the signing sub-account, while query/body `parentAddress` remains the raw parent Solana address.
- When you use the **main wallet** mnemonic or private key directly, you normally **do not** need `parentAddress`; the client defaults it from your own address. This is supported for compatibility, but API-wallet signing is recommended for routine use.

Example (sub-account key + main wallet as parent), see `examples/test_sui_taker_pingpong.py`:

```python
import os

client = DipcoinClient(
    True,
    Networks["SUI_STAGING"],  # use Networks["SUI_PROD"] on mainnet
    os.environ["DIPCOIN_PRIVATE_KEY"],  # sub-account / API trading key
    parentAddress="0x...main_wallet_address...",
)
```

For **mainnet**, pass `Networks["SUI_PROD"]` as the second argument instead of `SUI_STAGING` (see `src/dipcoin_client/constants.py`).

### Sui chain access

The client focuses on Diptrade API and relayer operations. Direct Sui GraphQL reads and transaction submission are outside the SDK surface. Use the Diptrade relayer methods for routine product operations.

If local Sui PTB construction becomes important, evaluate community tooling such as `pysui` or the Java reference implementation in `sui4j` as a separate package.

Add/remove margin uses the Diptrade relayer for Sui, Solana, and all supported EVM chains:

```python
await client.add_margin(MARKET_SYMBOLS.ETH, "1")
await client.remove_margin(MARKET_SYMBOLS.ETH, "0.5")
```

Before removing margin, the SDK can estimate the maximum from a humanized
position snapshot. The helper uses `fundingDue` and mirrors the protocol's
10^18 fixed-point arithmetic:

```python
from dipcoin_client import calculate_max_removable_margin

response = await client.get_user_position({"symbol": MARKET_SYMBOLS.ETH})
position = response["data"][0]
maximum = calculate_max_removable_margin(position)
conservative = calculate_max_removable_margin(position, safety_factor="0.98")
```

The value is only an estimate: oracle price and unsettled funding may change
before the relayer executes the removal. The optional `0.98` factor matches the
current backend safety buffer.

### API numeric scaling (10¹⁸)

Read endpoints such as order book, ticker, exchange info, orders, positions, trades, funding history, and account data now convert known 10¹⁸ fixed-point fields into human-readable strings without losing precision.

Websocket payloads for ticker, order book, recent trades, and known user / market update topics are also normalized before your listener callback receives them, so websocket handling stays consistent with REST reads.

Order placement and signatures still accept human-readable inputs and convert request fields to base-18 integers before submitting.

### Update: take profit & stop loss (plan orders)

The client supports **position-linked TP/SL plan orders** (single side per request: either TP or SL, not both; additive flow rather than editing existing plans in one call):

- `DipcoinClient.set_take_profit_plan(...)` — submit a take-profit plan close order (signed like a normal reduce-only order via `create_signed_order`).
- `DipcoinClient.set_stop_loss_plan(...)` — same for stop-loss.
- `DipcoinClient.get_position_tpsl_plans(position_id, tpsl_type, parent_address=...)` — list TP/SL plans for a position (`tpsl_type`: `"normal"` or `"position"`).

When setting a take-profit or stop-loss plan, omit `market_epoch` to use the cached epoch for that symbol in this source revision. With PyPI version 1.4.2, refresh market info and pass `market_epoch=client.contracts.get_market_epoch(symbol)` explicitly for a rebased market.

Human-readable prices and quantities should be aligned to the contract tick/step (or decimal precision) **before** calling these methods. You can use `normalize_price` / `normalize_qty` in `dipcoin_client.util` for simple `round(..., precision)` style formatting, or apply tick/step rounding in your strategy.

**`get_orders` and plan order types:** responses can include **ordinary limit/market orders and plan (TP/SL) orders** in the same list. Use the order field **`planOrderType`** to tell them apart:

| `planOrderType` | Meaning |
|-----------------|--------|
| `open` | Regular  order（open/close） |
| `takeProfit` | Take-profit plan order |
| `stopLoss` | Stop-loss plan order |

Filter or branch on this field when you only want classic working orders or only TP/SL plans.

### TP/SL example

`examples/19.take_profit_stop_loss.py` reads the current position, derives the
reduce-only close side, and submits separate plans for a limit take-profit and a
market stop-loss. It then queries `get_orders` so the response shows both plan
orders and their `planOrderType` values. The example records the initial order
hashes and cancels only the plans created during this run. Set
`SUBMIT_PLANS = False` for read-only mode.

```bash
source examples/.env
python examples/19.take_profit_stop_loss.py
```

The `TP_TRIGGER_PRICE` and `SL_TRIGGER_PRICE` values are the conditional
trigger prices. `TP_ORDER_PRICE` is the signed limit order price for the take-
profit plan. The stop-loss uses `ORDER_TYPE.MARKET` and `SL_ORDER_PRICE = 0`.

### Getting productive quickly

If you run into integration issues, **LLM / AI coding assistants** work well with this repo: point the tool at **`examples/`** and this README so it can map patterns (initialization, signing, orders, `parentAddress`) to your use case.

## Project Structure

```
diptrade-perp-client-python/
├── src/
│   ├── dipcoin_client/      # Main client package
│   └── sui_utils/            # SUI blockchain utilities
├── examples/                 # Example code
├── tests/                    # Test code
├── pyproject.toml           # Project configuration
└── requirements.in          # Dependencies list
```

## Troubleshooting

### Issue: coincurve Installation Error

**Solution**:
```bash
source venv/bin/activate
pip uninstall coincurve -y
pip install --no-cache-dir --force-reinstall coincurve==17.0.0
```

### Issue: Import Errors in PyCharm

**Error**: `ModuleNotFoundError: No module named 'sui_utils'`

**Solutions**:
1. Ensure `pip install -e .` has been run
2. Mark `src` directory as Sources Root in PyCharm
3. Configure Python interpreter paths correctly
4. Invalidate caches and restart PyCharm

### Issue: Build Errors

**Error**: `error: subprocess-exited-with-error`

**Solutions**:
1. Check Python version (should be 3.8-3.12)
2. Upgrade pip and setuptools:
   ```bash
   pip install --upgrade pip setuptools wheel
   ```
3. Install build tools:
   ```bash
   # macOS
   xcode-select --install
   
   # Ubuntu/Debian
   sudo apt-get install build-essential python3-dev
   ```

## Quick Reference

```bash
# Install project (development mode)
pip install -e .

# Uninstall project
pip uninstall dipcoin-client

# Check installed package
pip show dipcoin-client

# Upgrade pip
pip install --upgrade pip

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # macOS/Linux
```

## Notes

- **Python Version**: Use Python 3.8-3.12. Python 3.13 is not supported.
- **Virtual Environment**: Always use a virtual environment to isolate dependencies.
- **Security**: Never commit private keys or mnemonic phrases to version control.
- **Dependencies**: If you modify `pyproject.toml`, reinstall with `pip install -e .`

## License

See LICENSE file for details.
