# Sui integration decision

The SDK uses Diptrade API and relayer flows for trading, account reads, order
placement, cancellation, TP/SL plans, and margin operations. Direct Sui GraphQL
transport is not part of the SDK surface, so `SuiGraphQLClient` was removed.

Sui wallet support remains for wallet address derivation and protocol-specific
login, order, cancellation, and relayer signatures. `Contracts` remains for
exchange market metadata such as `perpId` and `marketEpoch`, which the signing
and relayer workflows use for every supported wallet type.

Local Sui PTB construction belongs in a separate package if it becomes a
requirement. The SDK does not bundle a direct Sui chain transport or PTB
builder.
