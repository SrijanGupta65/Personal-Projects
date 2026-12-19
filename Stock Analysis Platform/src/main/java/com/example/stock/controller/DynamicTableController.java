package com.example.stock.controller;

import com.example.stock.config.GoogleSheetConfig;
import com.example.stock.dto.*;
import com.example.stock.entity.AnalysisResult;
import com.example.stock.repository.AnalysisResultRepository;
import com.example.stock.repository.DynamicTableRepository;
import com.example.stock.service.AnalysisService;
import com.example.stock.service.DynamicTableService;
import com.example.stock.service.MultiSheetLoader;
import com.example.stock.strategy.PutSellStrategy;
import com.example.stock.strategy.StrategyAnalysisResult;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.*;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api")
@Tag(name = "Dynamic Sheets & Tables API")
public class DynamicTableController {

    private final DynamicTableService tableService;
    private final DynamicTableRepository tableRepository;
    private final MultiSheetLoader loader;
    private final GoogleSheetConfig sheetConfig;
    private final PutSellStrategy putSellStrategy;
    private final AnalysisResultRepository analysisResultRepository;
    private final AnalysisService analysisService;

    public DynamicTableController(
            DynamicTableService tableService,
            DynamicTableRepository tableRepository,
            MultiSheetLoader loader,
            GoogleSheetConfig sheetConfig,
            PutSellStrategy putSellStrategy,
            AnalysisResultRepository analysisResultRepository,
            AnalysisService analysisService
    ) {
        this.tableService = tableService;
        this.tableRepository = tableRepository;
        this.loader = loader;
        this.sheetConfig = sheetConfig;
        this.putSellStrategy = putSellStrategy;
        this.analysisResultRepository = analysisResultRepository;
        this.analysisService = analysisService;
    }

    /* =========================================================
       =============== GOOGLE SHEET LOADING ====================
       ========================================================= */

    @PostMapping("/sheets/loadAll")
    @Operation(summary = "Load all configured Google Sheets")
    public String loadAllSheets() throws Exception {
        loader.loadAllSheets(sheetConfig);
        return "All sheets loaded successfully";
    }

    @PostMapping("/sheets/load")
    @Operation(summary = "Load a single sheet by spreadsheetId and range")
    public String loadSingleSheet(
            @RequestParam String spreadsheetId,
            @RequestParam String range
    ) throws Exception {
        loader.loadSingleSheet(spreadsheetId, range);
        return "Sheet loaded successfully";
    }

    @PostMapping("/sheets/loadByName")
    @Operation(summary = "Load a sheet by configured table name")
    public String loadByName(@RequestParam String tableName) throws Exception {

        GoogleSheetConfig.Sheet sheet = sheetConfig.getSheets().stream()
                .filter(s -> s.tableName().equalsIgnoreCase(tableName))
                .findFirst()
                .orElseThrow(() ->
                        new IllegalArgumentException("No sheet configured with name: " + tableName)
                );

        loader.loadSingleSheet(sheet.getSpreadsheetId(), sheet.getRange());
        return "Loaded sheet: " + tableName;
    }

    /* =========================================================
       ===================== DATA ==============================
       ========================================================= */

    @PostMapping("/db/table/{table}/query")
    @Operation(summary = "Query table with pagination and filters")
    public PageResponse queryTable(
            @PathVariable String table,
            @RequestBody(required = false) List<FilterRequest> filters,
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "20") int size
    ) {
        return tableService.query(
                table,
                filters == null ? List.of() : filters,
                page,
                size
        );
    }

    @GetMapping("/db/table/{table}")
    @Operation(summary = "Read entire table (no pagination)")
    public List<Map<String, Object>> readTable(@PathVariable String table) {
        return tableRepository.findAll(table);
    }

    @GetMapping("/db/table/{table}/limit/{limit}")
    @Operation(summary = "Read table with limit")
    public List<Map<String, Object>> readTableLimited(
            @PathVariable String table,
            @PathVariable int limit
    ) {
        return tableRepository.findAll(table, limit);
    }

    @GetMapping("/db/table/{table}/column")
    @Operation(summary = "Filter by column equality")
    public List<Map<String, Object>> findByColumn(
            @PathVariable String table,
            @RequestParam String column,
            @RequestParam String value
    ) {
        return tableRepository.findByColumn(table, column, value);
    }
    
@PostMapping("/sheets/createAndLoad")
@Operation(summary = "Create and load a table dynamically using spreadsheetId, range, and table name")
public String createAndLoadTable(
        @RequestParam String spreadsheetId,
        @RequestParam String range,
        @RequestParam String tableName
) throws Exception {

    if (spreadsheetId.isBlank() || range.isBlank() || tableName.isBlank()) {
        throw new IllegalArgumentException("spreadsheetId, range, and tableName are required");
    }

    loader.loadSingleSheet(
            spreadsheetId,
            range,
            tableName   // 👈 explicit table name (no auto-generation)
    );

    return "Table '" + tableName + "' created and loaded successfully";
}

    /* =========================================================
       ===================== METADATA ==========================
       ========================================================= */

    @GetMapping("/db/tables")
    @Operation(summary = "List all loaded tables")
    public List<String> listTables() {
        return tableService.tables();
    }

    @GetMapping("/db/table/{table}/columns")
    @Operation(summary = "Get column metadata for table")
    public List<ColumnMeta> columnMetadata(@PathVariable String table) {
        return tableService.columns(table);
    }

    /* =========================================================
       ===================== ANALYSIS ==========================
       ========================================================= */

    @GetMapping("/stocks/analyze/{symbol}")
    @Operation(summary = "Analyze stock using Put-Sell strategy")
    public StrategyAnalysisResult analyze(@PathVariable String symbol) {
        return putSellStrategy.analyzeStock(symbol);
    }

    @GetMapping("/stocks/analyze/table/{table}")
    @Operation(summary = "Analyze all stocks in a table using Put-Sell strategy")
    public List<StrategyAnalysisResult> analyzeTable(@PathVariable String table) {
        return analysisService.analyzeTable(table);
    }

    @GetMapping("/analysis/results")
    @Operation(summary = "Get all persisted analysis results")
    public List<AnalysisResult> getAllAnalysisResults() {
        return analysisResultRepository.findAll();
    }

    @GetMapping("/analysis/results/{table}")
    @Operation(summary = "Get persisted analysis results for a specific table")
    public List<AnalysisResult> getAnalysisResultsByTable(@PathVariable String table) {
        return analysisResultRepository.findByTableName(table);
    }
}
