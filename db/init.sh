#!/usr/bin/env bash

set -e

psql -v ON_ERROR_STOP=1 \
    --username "$POSTGRES_USER" \
    --dbname "$POSTGRES_DB" \
    --set=db_name="$POSTGRES_DB" \
    --set=app_password="$BRIGHTSHOP_APP_PASSWORD" <<'SQL'

CREATE ROLE brightshop_app LOGIN
PASSWORD :'app_password';

REVOKE CREATE ON SCHEMA public FROM PUBLIC;

GRANT CONNECT ON DATABASE :"db_name"
TO brightshop_app;

GRANT USAGE ON SCHEMA public
TO brightshop_app;

GRANT SELECT ON TABLE products, orders, order_items
TO brightshop_app;

GRANT INSERT ON TABLE orders, order_items
TO brightshop_app;

GRANT UPDATE (stock) ON TABLE products
TO brightshop_app;

GRANT USAGE ON ALL SEQUENCES IN SCHEMA public
TO brightshop_app;

SELECT current_database() = 'brightshop_test'
AS is_test
\gset

\if :is_test

GRANT DELETE ON TABLE orders, order_items
TO brightshop_app;

\endif

SQL