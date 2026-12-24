/*

package com.example.stock.scheduler;

import com.example.stock.config.GoogleSheetConfig;
import com.example.stock.service.StockIngestionService;
import jakarta.annotation.PostConstruct;
import org.springframework.stereotype.Component;

@Component
public class PerSheetScheduler {

  private final GoogleSheetConfig config;
  private final StockIngestionService service;

  public PerSheetScheduler(GoogleSheetConfig c, StockIngestionService s){
    this.config = c; this.service = s;
  }

  @PostConstruct
  public void init(){
    config.getSheets().forEach(sheet -> service.ensureTable(sheet.tableName()));
  }
}
*/
