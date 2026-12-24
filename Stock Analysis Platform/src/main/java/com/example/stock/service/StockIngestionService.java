/*

package com.example.stock.service;

import java.math.BigDecimal;
import java.sql.Timestamp;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

@Service
public class StockIngestionService {

  private final JdbcTemplate jdbc;
  private static final DateTimeFormatter FMT =
      DateTimeFormatter.ofPattern("MM/dd/yyyy HH:mm:ss");

  public StockIngestionService(JdbcTemplate jdbc){ this.jdbc = jdbc; }

  public void ensureTable(String table){
    jdbc.execute(
      "CREATE TABLE IF NOT EXISTS "+table+" (" +
      "symbol VARCHAR(20) NOT NULL, " +
      "trade_time TIMESTAMP NOT NULL, " +
      "price DECIMAL(15,4), " +
      "volume BIGINT, " +
      "PRIMARY KEY(symbol, trade_time))"
    );
  }

  public void upsert(String table, String symbol, String tradeTime,
                     String price, String volume){
    BigDecimal p = parseDecimal(price);
    Long v = parseLong(volume);
    LocalDateTime t = LocalDateTime.parse(tradeTime, FMT);

    jdbc.update(
      "MERGE INTO "+table+" (symbol, trade_time, price, volume) KEY(symbol, trade_time) VALUES (?,?,?,?)",
      symbol, Timestamp.valueOf(t), p, v
    );
  }

  private BigDecimal parseDecimal(String v){
    if(v==null || v.isBlank()) return null;
    return new BigDecimal(v.replace("$","").replace("%","").replace(",","").replace("+",""));
  }

  private Long parseLong(String v){
    if(v==null || v.isBlank()) return null;
    return Long.parseLong(v.replace(",",""));
  }
}
*/
