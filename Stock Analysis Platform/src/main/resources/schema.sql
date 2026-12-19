CREATE TABLE IF NOT EXISTS stock_realtime (
 id BIGINT AUTO_INCREMENT PRIMARY KEY,
 symbol VARCHAR(20) NOT NULL,
 exchange VARCHAR(20),
 symbol_exchange VARCHAR(40),
 name VARCHAR(200),
 price DECIMAL(15,4),
 trade_time TIMESTAMP,
 data_delay INT,
 close_yest DECIMAL(15,4),
 change_value DECIMAL(15,4),
 change_pct DECIMAL(7,4),
 price_open DECIMAL(15,4),
 high DECIMAL(15,4),
 low DECIMAL(15,4),
 high52 DECIMAL(15,4),
 low52 DECIMAL(15,4),
 volume BIGINT,
 volume_avg BIGINT,
 pe DECIMAL(10,4),
 eps DECIMAL(10,4),
 beta DECIMAL(6,3),
 shares BIGINT,
 market_cap DECIMAL(20,2),
 currency VARCHAR(10)
);

CREATE INDEX IF NOT EXISTS idx_symbol ON stock_realtime(symbol);
CREATE INDEX IF NOT EXISTS idx_trade_time ON stock_realtime(trade_time);
CREATE INDEX IF NOT EXISTS idx_symbol_trade_time ON stock_realtime(symbol, trade_time);

CREATE TABLE IF NOT EXISTS analysis_result (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    stock_symbol VARCHAR(20),
    qualified BOOLEAN,
    failure_reason VARCHAR(255),
    score DOUBLE,
    recommended BOOLEAN,
    recommendation_reason VARCHAR(255),
    status VARCHAR(50),
    expiry_date VARCHAR(50),
    table_name VARCHAR(100),
    analyzed_at TIMESTAMP
);
