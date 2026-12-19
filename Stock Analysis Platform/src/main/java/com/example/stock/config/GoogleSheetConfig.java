package com.example.stock.config;

import java.util.List;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import lombok.Getter;
import lombok.Setter;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;
import org.springframework.validation.annotation.Validated;

@Component
@ConfigurationProperties(prefix = "google.sheets")
@Validated
@Getter
@Setter
public class GoogleSheetConfig {

    @NotEmpty(message = "At least one sheet must be configured")
    private List<Sheet> sheets;

    @Getter
    @Setter
    public static class Sheet {

        @NotBlank(message = "Spreadsheet ID must not be blank")
        private String spreadsheetId;

        @NotBlank(message = "Range must not be blank")
        private String range;

        private long refreshMs = 600_000; // default 10 minutes

        public String tableName() {
            return ("stock_" +
                    spreadsheetId.substring(0, 8) + "_" +
                    range.replaceAll("[^A-Za-z]", "")
            ).toLowerCase();
        }
    }
}
