/*
package com.example.stock.config;

import jakarta.annotation.PostConstruct;
import org.springframework.stereotype.Component;

@Component
public class GoogleSheetConfigValidator {

    private final GoogleSheetConfig config;

    public GoogleSheetConfigValidator(GoogleSheetConfig config) {
        this.config = config;
    }

    @PostConstruct
    public void validate() {
        if (config.getSheets() == null || config.getSheets().isEmpty()) {
            throw new IllegalStateException("No sheets configured!");
        }

        for (int i = 0; i < config.getSheets().size(); i++) {
            GoogleSheetConfig.Sheet sheet = config.getSheets().get(i);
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
    }
}
*/
