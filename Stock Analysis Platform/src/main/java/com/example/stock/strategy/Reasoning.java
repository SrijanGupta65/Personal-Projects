package com.example.stock.strategy;

import lombok.Getter;
import lombok.Setter;

/**
 * Contains the reasoning/explanation for each scoring factor in strategy analysis.
 * Helps understand why a stock received a particular score.
 */
@Getter
@Setter
public class Reasoning {
    private String strategyCapQualifier;
    private String stockCapQualifier;
    private String earningsTimingQualifier;
    private String earningsUpdateQualifier;
    private String earningsDistance;
    private String optionExpiry;
    private String dividendYield;
    private String pricePositioning;
    private String strikeDistance;
}
