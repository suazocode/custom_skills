Count orders before joining in dim_customers

Refactor only. Counts orders per customer first, so the final select no longer needs
a five-column group by. Output is unchanged, and a unit test covers customers with
no orders.
