package com.example.stock.service;

import com.example.stock.config.GoogleSheetConfig;
import com.google.api.services.sheets.v4.Sheets;
import com.google.api.services.sheets.v4.model.Sheet;
import com.google.api.services.sheets.v4.model.Spreadsheet;
import com.google.api.services.sheets.v4.model.ValueRange;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

import java.util.*;
import java.util.stream.Collectors;
import java.util.stream.IntStream;

@Service
public class MultiSheetLoader {

    private final JdbcTemplate jdbcTemplate;
    private final Sheets sheets;

    public MultiSheetLoader(JdbcTemplate jdbcTemplate, Sheets sheets) {
        this.jdbcTemplate = jdbcTemplate;
        this.sheets = sheets;
    }

    /**
     * Load a single sheet by spreadsheetId and range
     */
    public void loadSingleSheet(String spreadsheetId, String range) throws Exception {

        if (spreadsheetId == null || spreadsheetId.isBlank()) {
            throw new IllegalArgumentException("Spreadsheet ID must not be blank");
        }
        if (range == null || range.isBlank()) {
            throw new IllegalArgumentException("Range must not be blank");
        }

        ValueRange response = sheets.spreadsheets().values()
                .get(spreadsheetId, range)
                .execute();

        List<List<Object>> rows = response.getValues();
        if (rows == null || rows.size() < 2) return; // skip empty sheets

        List<String> headers = normalizeAndValidateHeaders(rows.get(0));

        List<Object> sampleRow = rows.get(1);

        // Use range as fallback table name
        String tableName = normalize(range);

        jdbcTemplate.execute("DROP TABLE IF EXISTS \"" + tableName + "\"");
        jdbcTemplate.execute(buildCreateSql(tableName, headers, rows.subList(1, rows.size())));
        insertData(tableName, headers, rows.subList(1, rows.size()));
    }

    /**
     * Load all sheets from Google Sheet config
     */
    public void loadAllSheets(GoogleSheetConfig config) throws Exception {
        if (config.getSheets() == null || config.getSheets().isEmpty()) return;

        for (GoogleSheetConfig.Sheet sheetConfig : config.getSheets()) {
            ValueRange response = sheets.spreadsheets().values()
                    .get(sheetConfig.getSpreadsheetId(), sheetConfig.getRange())
                    .execute();

            List<List<Object>> rows = response.getValues();
            if (rows == null || rows.size() < 2) continue;

            List<String> headers = normalizeAndValidateHeaders(rows.get(0));
            List<Object> sampleRow = rows.get(1);

            // Use sheet name from range, e.g., StockAnalysis!$B$17:$W$33 → StockAnalysis
            String tableName = sheetConfig.getRange().split("!")[0];
            tableName = normalize(tableName);

            jdbcTemplate.execute("DROP TABLE IF EXISTS \"" + tableName + "\"");
            jdbcTemplate.execute(buildCreateSql(tableName, headers, rows.subList(1, rows.size())));
            insertData(tableName, headers, rows.subList(1, rows.size()));
        }
    }

    public void loadSingleSheet(String spreadsheetId, String range, String tableName) throws Exception {
    {

        if (spreadsheetId == null || spreadsheetId.isBlank()) {
            throw new IllegalArgumentException("Spreadsheet ID must not be blank");
        }
        if (range == null || range.isBlank()) {
            throw new IllegalArgumentException("Range must not be blank");
        }

        ValueRange response = sheets.spreadsheets().values()
                .get(spreadsheetId, range)
                .execute();

        List<List<Object>> rows = response.getValues();
        if (rows == null || rows.size() < 2) return; // skip empty sheets

        List<String> headers = normalizeAndValidateHeaders(rows.get(0));

        List<Object> sampleRow = rows.get(1);

        jdbcTemplate.execute("DROP TABLE IF EXISTS \"" + tableName + "\"");
        jdbcTemplate.execute(buildCreateSql(tableName, headers, rows.subList(1, rows.size())));
        insertData(tableName, headers, rows.subList(1, rows.size()));
    }
}

    // --- Helper methods ---
    private List<String> normalizeAndValidateHeaders(List<Object> rawHeaders) {
        List<String> headers = new ArrayList<>();
        Set<String> seen = new HashSet<>();
        for (int i = 0; i < rawHeaders.size(); i++) {
            String raw = rawHeaders.get(i) == null ? "" : rawHeaders.get(i).toString();
            String normalized = raw.trim().toLowerCase().replaceAll("[^a-z0-9_]", "_");
            if (normalized.isBlank()) throw new IllegalStateException("Invalid column at position " + i);
            String unique = normalized;
            int counter = 1;
            while (seen.contains(unique)) unique = normalized + "_" + counter++;
            seen.add(unique);
            headers.add(unique);
        }
        return headers;
    }

    private String normalize(String name) {
        String tableName = name.split("!")[0];
        return tableName.trim()
                .toLowerCase()
                .replaceAll("[^a-z0-9_]", "_");
    }

    private String buildCreateSql(
            String table,
            List<String> headers,
            List<List<Object>> rows
    ) {
        String columns = IntStream.range(0, headers.size())
                .mapToObj(i -> {
                    List<Object> samples = rows.stream()
                            .limit(10) // inspect first 10 rows
                            .map(r -> i < r.size() ? r.get(i) : null)
                            .toList();

                    String sqlType = SqlTypeResolver.resolveColumnType(samples);
                    return headers.get(i) + " " + sqlType;
                })
                .collect(Collectors.joining(", "));

        return "CREATE TABLE \"" + table + "\" (" + columns + ")";
    }


    private void insertData(String table, List<String> headers, List<List<Object>> rows) {
        String sql = "INSERT INTO \"" + table + "\" (" +
                String.join(",", headers) + ") VALUES (" +
                headers.stream().map(h -> "?").collect(Collectors.joining(",")) + ")";
        for (List<Object> row : rows) {
            Object[] params = new Object[headers.size()];
            for (int i = 0; i < headers.size(); i++) params[i] = i < row.size() ? row.get(i) : null;
            jdbcTemplate.update(sql, params);
        }
    }
}
