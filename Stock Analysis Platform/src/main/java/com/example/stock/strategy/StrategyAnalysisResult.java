package com.example.stock.strategy;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.Setter;

/**
 * Result object for put-sell strategy analysis on a stock.
 * Holds the outcome of the analysis including qualification status, score, and recommendation.
 */
@Getter
@Setter
@AllArgsConstructor
public class StrategyAnalysisResult {



    // TODO: some of these fileds will be common across all the strategy, but some may be specific to some strategy.
    //  for specific strategies, you can extend this class to more output parameters.
    private String stockSymbol;
    private boolean qualified;
    private String failureReason;
    private double score;
    private boolean recommended;
    private String recommendationReason;
    private String status; // "NOT_FOUND", "NOT_QUALIFIED", "NOT_RECOMMENDED", "RECOMMENDED"
    private String expiryDate;
    private Reasoning reasoning;

    public StrategyAnalysisResult() {

    }

    @Getter
    public enum RecommendationReason {
        STOCK_NOT_FOUND("Stock not found"),
        CONFIGURATIONS_NOT_FOUND("Configurations not found"),
        FAILED_QUALIFICATION("Failed qualification checks"),
        SCORE_NOT_POSITIVE("Score <= 0"),
        SCORE_POSITIVE("Score > 0");

        private final String message;

        RecommendationReason(String message) {
            this.message = message;
        }

    }

    /**
     * Stock not found in database
     */
    public StrategyAnalysisResult notFound(String stockSymbol) {
        return new StrategyAnalysisResult(
                stockSymbol,
                false,
                "Stock symbol not found in database",
                0.0,
                false,
                RecommendationReason.STOCK_NOT_FOUND.getMessage(),
                "NOT_FOUND",
                null,
                null
        );
    }

    /**
     * Stock configurations not found
     */
    public StrategyAnalysisResult configurationsNotFound() {
        return new StrategyAnalysisResult(
                stockSymbol,
                false,
                "Configurations not entered/found",
                0.0,
                false,
                RecommendationReason.CONFIGURATIONS_NOT_FOUND.getMessage(),
                "NOT_FOUND",
                null,
                null
        );
    }

    /**
     * Stock failed qualification checks
     */
    public StrategyAnalysisResult notQualified(String stockSymbol, String failureReason) {
        return new StrategyAnalysisResult(
                stockSymbol,
                false,
                failureReason,
                0.0,
                false,
                RecommendationReason.FAILED_QUALIFICATION.getMessage(),
                "NOT_QUALIFIED",
                null,
                null
        );
    }

    /**
     * Stock qualified but score is <= 0
     */
    public StrategyAnalysisResult notRecommended(String stockSymbol, double score) {
        return new StrategyAnalysisResult(
                stockSymbol,
                true,
                null,
                score,
                false,
                RecommendationReason.SCORE_NOT_POSITIVE.getMessage(),
                "NOT_RECOMMENDED",
                expiryDate,
                null
        );
    }

    /**
     * Stock qualified and score > 0
     */
    public StrategyAnalysisResult recommended(String stockSymbol, double score) {
        return new StrategyAnalysisResult(
                stockSymbol,
                true,
                null,
                score,
                true,
                RecommendationReason.SCORE_POSITIVE.getMessage(),
                "RECOMMENDED",
                expiryDate,
                null
        );
    }
}
