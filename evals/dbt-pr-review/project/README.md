# shop

A small dbt project on DuckDB. `profiles.yml` is in this folder.

    dbt seed
    dbt run
    dbt build --exclude-resource-type seed

The `run` step comes first because dbt can't unit test an incremental model until
its table exists. CI does the same.
