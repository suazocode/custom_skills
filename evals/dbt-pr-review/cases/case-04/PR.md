Widen the fct_orders lookback from 1 day to 3

The loader sometimes re-runs a weekend's batches on a Monday. Three days covers a
long weekend. Rows are merged on order_id, so picking them up again is safe.
