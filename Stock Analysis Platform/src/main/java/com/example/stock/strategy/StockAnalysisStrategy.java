package com.example.stock.strategy;


/**
 * Interface for stock analysis strategies.
 * All strategies must implement a main analysis method.
 */
public interface StockAnalysisStrategy {

    /**
     * Analyzes a stock and returns the strategy analysis result.
     *
     * @param stockSymbol the symbol of the stock to analyze
     * @return the analysis result with qualification status, score, and recommendation
     */
    StrategyAnalysisResult analyzeStock(String stockSymbol);
}
