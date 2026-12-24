package com.example.stock.service;

import com.example.stock.entity.AnalysisResult;
import com.example.stock.repository.AnalysisResultRepository;
import com.example.stock.repository.DynamicTableRepository;
import com.example.stock.strategy.PutSellStrategy;
import com.example.stock.strategy.StrategyAnalysisResult;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

@Service
public class AnalysisService {

    private final DynamicTableRepository tableRepository;
    private final PutSellStrategy putSellStrategy;
    private final AnalysisResultRepository analysisResultRepository;

    public AnalysisService(DynamicTableRepository tableRepository,
                           PutSellStrategy putSellStrategy,
                           AnalysisResultRepository analysisResultRepository) {
        this.tableRepository = tableRepository;
        this.putSellStrategy = putSellStrategy;
        this.analysisResultRepository = analysisResultRepository;
    }

    public List<StrategyAnalysisResult> analyzeTable(String table) {
        List<Map<String, Object>> rows = tableRepository.findAll(table);
        List<StrategyAnalysisResult> results = new ArrayList<>();
        for (Map<String, Object> row : rows) {
            Object symbolObj = row.get("symbol");
            if (symbolObj != null) {
                String symbol = symbolObj.toString().trim();
                if (!symbol.isEmpty()) {
                    StrategyAnalysisResult result = putSellStrategy.analyzeStock(symbol);
                    results.add(result);

                    // Persist the result
                    AnalysisResult analysisResult = new AnalysisResult();
                    analysisResult.setStockSymbol(result.getStockSymbol());
                    analysisResult.setQualified(result.isQualified());
                    analysisResult.setFailureReason(result.getFailureReason());
                    analysisResult.setScore(result.getScore());
                    analysisResult.setRecommended(result.isRecommended());
                    analysisResult.setRecommendationReason(result.getRecommendationReason());
                    analysisResult.setStatus(result.getStatus());
                    analysisResult.setExpiryDate(result.getExpiryDate());
                    analysisResult.setTableName(table);
                    analysisResult.setAnalyzedAt(LocalDateTime.now());
                    analysisResultRepository.save(analysisResult);
                }
            }
        }
        return results;
    }
}
