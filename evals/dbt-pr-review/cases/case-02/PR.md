Simplify fct_order_balances

Reads items and payments straight from staging instead of going through two
intermediate models. Fewer hops, same columns, one row per order. All tests pass.
