package com.example.stock.service;

import com.example.stock.dto.*;
import com.example.stock.repository.DynamicTableRepository;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class DynamicTableService {

    private final DynamicTableRepository repo;

    public DynamicTableService(DynamicTableRepository repo) {
        this.repo = repo;
    }

    public PageResponse query(
            String table,
            List<FilterRequest> filters,
            int page,
            int size
    ) {
        return new PageResponse(
                repo.fetch(table, filters, page, size),
                page,
                size
        );
    }

    public List<String> tables() {
        return repo.listTables();
    }

    public List<ColumnMeta> columns(String table) {
        return repo.getColumns(table);
    }
}
