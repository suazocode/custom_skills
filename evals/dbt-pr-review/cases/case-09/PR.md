Use the order date as the fct_orders watermark

loaded_at is a technical column. ordered_at is the date the business uses, so the
incremental filter now uses that. The one-day lookback stays.
