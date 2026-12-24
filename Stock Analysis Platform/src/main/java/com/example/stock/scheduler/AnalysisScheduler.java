package com.example.stock.scheduler;

import com.example.stock.service.AnalysisService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
public class AnalysisScheduler {

    private static final Logger logger = LoggerFactory.getLogger(AnalysisScheduler.class);

    private final AnalysisService analysisService;

    @Value("${analysis.table.name:stockanalysis}")
    private String tableName;

    public AnalysisScheduler(AnalysisService analysisService) {
        this.analysisService = analysisService;
    }

    @Scheduled(fixedRate = 180000) // 3 minutes = 180000 milliseconds
    public void runAnalysis() {
        logger.info("Starting scheduled analysis for table: {}", tableName);
        try {
            var results = analysisService.analyzeTable(tableName);
            logger.info("Completed scheduled analysis for table: {}, analyzed {} stocks", tableName, results.size());
        } catch (Exception e) {
            logger.error("Error during scheduled analysis for table: {}", tableName, e);
        }
    }
}
