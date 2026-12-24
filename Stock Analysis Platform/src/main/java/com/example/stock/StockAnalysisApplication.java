
package com.example.stock;

import com.example.stock.config.GoogleSheetConfig;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableScheduling
//@EnableConfigurationProperties(GoogleSheetConfig.class)
public class StockAnalysisApplication {
  public static void main(String[] args) {
    SpringApplication.run(StockAnalysisApplication.class, args);
  }
}
