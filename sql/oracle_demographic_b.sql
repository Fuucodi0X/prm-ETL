SELECT
  acc.ACCOUNT_ID AS account_id,
  acc.ACCOUNT_NUMBER AS account_number,
  c.CUSTOMER_CODE AS customer_code,
  c.FIRST_NAME AS customer_first_name,
  c.LAST_NAME AS customer_last_name,
  p.PRODUCT_NAME AS product_name,
  p.PRODUCT_CATEGORY AS product_category,
  b.BRANCH_CODE AS branch_code,
  b.BRANCH_NAME AS branch_name,
  b.REGION_NAME AS branch_region,
  st.STATUS_NAME AS status_name,
  st.STATUS_GROUP AS status_group,
  TO_CHAR(acc.OPENED_DATE, 'YYYY-MM-DD') AS opened_date,
  acc.CURRENT_BALANCE AS current_balance,
  TO_CHAR(acc.{watermark_column}, 'YYYY-MM-DD"T"HH24:MI:SS') AS last_updated_at
FROM {schema}.ACCOUNTS acc
JOIN {schema}.CUSTOMERS c ON acc.CUSTOMER_ID = c.CUSTOMER_ID
JOIN {schema}.ACCOUNT_PRODUCTS p ON acc.PRODUCT_ID = p.PRODUCT_ID
JOIN {schema}.BRANCHES b ON acc.BRANCH_ID = b.BRANCH_ID
JOIN {schema}.ACCOUNT_STATUS st ON acc.STATUS_ID = st.STATUS_ID
WHERE acc.{watermark_column} > TO_TIMESTAMP('{watermark_value}', 'YYYY-MM-DD"T"HH24:MI:SS')
ORDER BY acc.{watermark_column}
