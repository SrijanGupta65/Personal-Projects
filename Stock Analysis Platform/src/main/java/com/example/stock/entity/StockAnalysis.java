package com.example.stock.entity;

import lombok.*;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class StockAnalysis {

    // Identifiers
    private String symbol;
    private String exchange;
    private String symbolForFormula;
    private String stockName;

    // Price Data
    private BigDecimal currentPrice;
    private BigDecimal support = BigDecimal.valueOf(130.0); // Hardcoded support level
    private BigDecimal resistance;
    private BigDecimal incrementUnit;

    // Trading Thresholds
    private BigDecimal sellProtectGains = BigDecimal.valueOf(135.0); // Hardcoded: Sell -> Protect Gains/Minimize Losses
    private BigDecimal buy = BigDecimal.valueOf(160.0); // Hardcoded buy price
    private BigDecimal average = BigDecimal.valueOf(140.0); // Hardcoded average price
    private BigDecimal accumulate;
    private BigDecimal sellBookProfits;

    // Dates
    private LocalDate earningsDate = LocalDate.now().plusDays(45); // Hardcoded: 45 days from now
    private LocalDate exDividendDate = LocalDate.now().plusDays(60); // Hardcoded: 60 days from now

    // Dividend & Valuation
    private BigDecimal estimatedDividendYield = BigDecimal.valueOf(2.5); // Hardcoded dividend yield
    private BigDecimal payoutRatio;
    private BigDecimal morningStarFairValue;

    // Rankings & Notes
    private String zacksRank;
    private String remarks;
    private LocalDateTime lastUpdated;
    private String alert;
}
