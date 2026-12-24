package com.example.stock.bootstrap;

import com.example.stock.config.GoogleSheetConfig;
import com.example.stock.service.MultiSheetLoader;
import jakarta.annotation.PostConstruct;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

@Component
public class GoogleSheetStartupLoader {

    private static final Logger log =
            LoggerFactory.getLogger(GoogleSheetStartupLoader.class);

    private final GoogleSheetConfig sheetConfig;
    private final MultiSheetLoader loader;

    public GoogleSheetStartupLoader(
            GoogleSheetConfig sheetConfig,
            MultiSheetLoader loader
    ) {
        this.sheetConfig = sheetConfig;
        this.loader = loader;
    }

    @PostConstruct
    public void loadOnStartup() {
        if (sheetConfig.getSheets() == null || sheetConfig.getSheets().isEmpty()) {
            throw new IllegalStateException("No Google Sheets configured. Skipping startup load.");
        }

        for (int i = 0; i < sheetConfig.getSheets().size(); i++) {
            GoogleSheetConfig.Sheet sheet = sheetConfig.getSheets().get(i);
            if (sheet.getSpreadsheetId() == null || sheet.getSpreadsheetId().isBlank()) {
                throw new IllegalStateException(
                        "Spreadsheet ID missing for sheet " + i
                );
            }
            if (sheet.getRange() == null || sheet.getRange().isBlank()) {
                throw new IllegalStateException(
                        "Range missing for sheet " + i
                );
            }
            if (sheet.getRefreshMs() <= 0) {
                throw new IllegalStateException(
                        "refreshMs must be > 0 for sheet " + i
                );
            }
        }

        log.info("Loading {} Google Sheets on startup",
                sheetConfig.getSheets().size());

        sheetConfig.getSheets().forEach(sheet -> {
            try {
                log.info("Loading sheet: {}", sheet.getSpreadsheetId());
                loader.loadSingleSheet(
                        sheet.getSpreadsheetId(),
                        sheet.getRange()
                );
            } catch (Exception e) {
                throw new IllegalStateException(
                        "Failed to load Google Sheet on startup: " +
                                sheet.getSpreadsheetId(),
                        e
                );
            }
        });

        log.info("All Google Sheets loaded successfully on startup");
    }
}
