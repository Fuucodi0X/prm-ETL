SELECT
  c.CUSTOMER_ID AS customer_id,
  c.CUSTOMER_CODE AS customer_code,
  c.FIRST_NAME AS first_name,
  c.LAST_NAME AS last_name,
  TO_CHAR(c.DATE_OF_BIRTH, 'YYYY-MM-DD') AS date_of_birth,
  s.SEGMENT_NAME AS segment_name,
  s.RISK_TIER AS risk_tier,
  a.LINE1 AS address_line1,
  a.CITY AS city,
  a.STATE_CODE AS state_code,
  a.POSTAL_CODE AS postal_code,
  cc.EMAIL AS email,
  cc.PHONE_NUMBER AS phone_number,
  cc.CHANNEL_PREFERENCE AS channel_preference,
  TO_CHAR(c.{watermark_column}, 'YYYY-MM-DD"T"HH24:MI:SS') AS last_updated_at
FROM {schema}.CUSTOMERS c
JOIN {schema}.CUSTOMER_SEGMENTS s ON c.SEGMENT_ID = s.SEGMENT_ID
JOIN {schema}.CUSTOMER_ADDRESS_MAP cam ON c.CUSTOMER_ID = cam.CUSTOMER_ID
JOIN {schema}.ADDRESSES a ON cam.ADDRESS_ID = a.ADDRESS_ID
LEFT JOIN {schema}.CONTACT_CHANNELS cc ON c.CUSTOMER_ID = cc.CUSTOMER_ID
WHERE c.{watermark_column} > TO_TIMESTAMP('{watermark_value}', 'YYYY-MM-DD"T"HH24:MI:SS')
ORDER BY c.{watermark_column}
