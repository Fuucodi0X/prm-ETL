USE prm;

CREATE TABLE IF NOT EXISTS digital_customer_identity (
    customer_id BIGINT PRIMARY KEY,
    external_customer_code VARCHAR(50) NOT NULL,
    full_name VARCHAR(200) NOT NULL,
    email VARCHAR(200) NOT NULL,
    mobile_number VARCHAR(30),
    birth_year INT,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);

CREATE TABLE IF NOT EXISTS digital_channel_profile (
    profile_id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    preferred_channel VARCHAR(30) NOT NULL,
    app_platform VARCHAR(20) NOT NULL,
    app_version VARCHAR(20),
    login_frequency_30d INT NOT NULL,
    updated_at DATETIME NOT NULL,
    CONSTRAINT fk_profile_customer FOREIGN KEY (customer_id) REFERENCES digital_customer_identity(customer_id)
);

CREATE TABLE IF NOT EXISTS digital_device_registry (
    device_id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    device_type VARCHAR(30) NOT NULL,
    os_name VARCHAR(30) NOT NULL,
    os_version VARCHAR(30),
    last_seen_at DATETIME NOT NULL,
    trust_level VARCHAR(20) NOT NULL,
    CONSTRAINT fk_device_customer FOREIGN KEY (customer_id) REFERENCES digital_customer_identity(customer_id)
);

CREATE TABLE IF NOT EXISTS digital_consent_preferences (
    consent_id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    email_opt_in TINYINT(1) NOT NULL,
    sms_opt_in TINYINT(1) NOT NULL,
    push_opt_in TINYINT(1) NOT NULL,
    privacy_version VARCHAR(20) NOT NULL,
    updated_at DATETIME NOT NULL,
    CONSTRAINT fk_consent_customer FOREIGN KEY (customer_id) REFERENCES digital_customer_identity(customer_id)
);

CREATE TABLE IF NOT EXISTS digital_engagement_metrics (
    metric_id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    avg_session_minutes DECIMAL(6,2) NOT NULL,
    monthly_transactions INT NOT NULL,
    product_views_30d INT NOT NULL,
    churn_risk_score DECIMAL(5,2) NOT NULL,
    metric_month VARCHAR(7) NOT NULL,
    updated_at DATETIME NOT NULL,
    CONSTRAINT fk_metric_customer FOREIGN KEY (customer_id) REFERENCES digital_customer_identity(customer_id)
);

INSERT INTO digital_customer_identity VALUES
(20001, 'CUST-1000', 'Emma Carter', 'emma.carter@example.org', '+1-972-555-0100', 1986, '2024-01-12 08:00:00', '2026-02-25 08:10:00'),
(20002, 'CUST-1001', 'Liam Nguyen', 'liam.nguyen@example.org', '+1-512-555-0101', 1979, '2024-03-10 11:12:00', '2026-02-26 09:22:00'),
(20003, 'CUST-1002', 'Olivia Martinez', 'olivia.martinez@example.org', '+1-602-555-0102', 1992, '2024-06-18 13:33:00', '2026-02-27 12:04:00'),
(20004, 'CUST-1003', 'Noah Patel', 'noah.patel@example.org', '+1-619-555-0103', 1988, '2024-09-01 10:45:00', '2026-02-28 16:40:00'),
(20005, 'CUST-1004', 'Sophia Reed', 'sophia.reed@example.org', '+1-512-555-0104', 1990, '2024-10-30 07:51:00', '2026-03-01 07:20:00');

INSERT INTO digital_channel_profile VALUES
(30001, 20001, 'MOBILE_APP', 'iOS', '18.0', 20, '2026-02-25 08:11:00'),
(30002, 20002, 'WEB_PORTAL', 'WEB', 'NA', 9, '2026-02-26 09:25:00'),
(30003, 20003, 'MOBILE_APP', 'Android', '15', 15, '2026-02-27 12:10:00'),
(30004, 20004, 'MOBILE_APP', 'iOS', '17.4', 3, '2026-02-28 16:45:00'),
(30005, 20005, 'WEB_PORTAL', 'WEB', 'NA', 12, '2026-03-01 07:22:00');

INSERT INTO digital_device_registry VALUES
(40001, 20001, 'PHONE', 'iOS', '18.0', '2026-02-25 08:30:00', 'HIGH'),
(40002, 20002, 'LAPTOP', 'Windows', '11', '2026-02-26 09:50:00', 'MEDIUM'),
(40003, 20003, 'PHONE', 'Android', '15', '2026-02-27 12:35:00', 'HIGH'),
(40004, 20004, 'TABLET', 'iOS', '17.4', '2026-02-28 17:00:00', 'LOW'),
(40005, 20005, 'LAPTOP', 'macOS', '14.6', '2026-03-01 07:40:00', 'MEDIUM');

INSERT INTO digital_consent_preferences VALUES
(50001, 20001, 1, 1, 1, 'v4.0', '2026-02-25 08:12:00'),
(50002, 20002, 1, 0, 1, 'v4.0', '2026-02-26 09:30:00'),
(50003, 20003, 1, 1, 0, 'v4.1', '2026-02-27 12:12:00'),
(50004, 20004, 0, 1, 0, 'v4.1', '2026-02-28 16:50:00'),
(50005, 20005, 1, 1, 1, 'v4.1', '2026-03-01 07:25:00');

INSERT INTO digital_engagement_metrics VALUES
(60001, 20001, 11.30, 23, 44, 0.12, '2026-02', '2026-02-25 08:35:00'),
(60002, 20002, 7.15, 8, 17, 0.28, '2026-02', '2026-02-26 09:58:00'),
(60003, 20003, 9.75, 14, 26, 0.16, '2026-02', '2026-02-27 12:40:00'),
(60004, 20004, 3.60, 4, 8, 0.71, '2026-02', '2026-02-28 17:04:00'),
(60005, 20005, 10.00, 16, 31, 0.20, '2026-03', '2026-03-01 07:42:00');
