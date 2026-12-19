/*
package com.example.stock;

import com.example.stock.entity.StockRealtime;
import com.example.stock.repository.StockRealtimeRepository;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest;

import java.math.BigDecimal;
import java.time.LocalDateTime;

import static org.assertj.core.api.Assertions.assertThat;

@DataJpaTest
class SheetToDbMappingTest {

 @Autowired
 StockRealtimeRepository repo;

 @Test
 void mappingWorks() {
   StockRealtime s = new StockRealtime();
   s.setSymbol("OUST");
   s.setPrice(new BigDecimal("22.46"));
   s.setTradeTime(LocalDateTime.of(2025,12,16,13,57,34));
   s.setVolume(690600L);

   repo.save(s);

   StockRealtime db = repo.findBySymbol("OUST");
   assertThat(db.getPrice()).isEqualByComparingTo("22.46");
   assertThat(db.getVolume()).isEqualTo(690600L);
 }
}
*/