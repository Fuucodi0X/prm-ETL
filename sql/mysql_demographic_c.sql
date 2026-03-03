SELECT
  dci.customer_id AS customer_id,
  dci.external_customer_code AS external_customer_code,
  dci.full_name AS full_name,
  dci.email AS email,
  dci.mobile_number AS mobile_number,
  dcp.preferred_channel AS preferred_channel,
  dcp.app_platform AS app_platform,
  dcp.login_frequency_30d AS login_frequency_30d,
  ddr.device_type AS device_type,
  ddr.os_name AS os_name,
  ddr.trust_level AS trust_level,
  dcon.email_opt_in AS email_opt_in,
  dcon.sms_opt_in AS sms_opt_in,
  dcon.push_opt_in AS push_opt_in,
  dem.avg_session_minutes AS avg_session_minutes,
  dem.monthly_transactions AS monthly_transactions,
  dem.product_views_30d AS product_views_30d,
  dem.churn_risk_score AS churn_risk_score,
  DATE_FORMAT(dcp.{watermark_column}, '%Y-%m-%dT%H:%i:%s') AS updated_at
FROM digital_customer_identity dci
JOIN digital_channel_profile dcp ON dci.customer_id = dcp.customer_id
JOIN digital_device_registry ddr ON dci.customer_id = ddr.customer_id
JOIN digital_consent_preferences dcon ON dci.customer_id = dcon.customer_id
JOIN digital_engagement_metrics dem ON dci.customer_id = dem.customer_id
WHERE dcp.{watermark_column} > '{watermark_value}'
ORDER BY dcp.{watermark_column}
