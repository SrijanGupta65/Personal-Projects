package com.example.stock.repository;

import com.example.stock.dto.FilterRequest;
import com.example.stock.dto.ColumnMeta;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.util.*;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

@Repository
public class DynamicTableRepository {

    private final JdbcTemplate jdbcTemplate;

    private static final Pattern SAFE_NAME = Pattern.compile("^[A-Za-z0-9_]+$");

    public DynamicTableRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    /**
     * Fetch all rows from a dynamic table
     */
    public List<Map<String, Object>> findAll(String tableName) {
        validateTableName(tableName);
        return jdbcTemplate.queryForList("SELECT * FROM \"" + tableName.toLowerCase() + "\"");
    }

    /**
     * Fetch rows with limit
     */
    public List<Map<String, Object>> findAll(String tableName, int limit) {
        validateTableName(tableName);
        return jdbcTemplate.queryForList(
                "SELECT * FROM \"" + tableName.toLowerCase() + "\" LIMIT ?",
                limit
        );
    }

    /**
     * Fetch by column equality (safe)
     */
    public List<Map<String, Object>> findByColumn(
            String tableName,
            String column,
            Object value
    ) {
        validateTableName(tableName);
        validateColumnName(column);

        String sql = "SELECT * FROM \"" + tableName.toLowerCase() + "\"" +
                " WHERE " + column + " = ?";

        return jdbcTemplate.queryForList(sql, value);
    }

    /**
     * Fetch with arbitrary WHERE clause (advanced)
     * Example:
     *   whereClause = "price > ? AND volume > ?"
     */
    public List<Map<String, Object>> query(
            String tableName,
            String whereClause,
            Object... args
    ) {
        validateTableName(tableName);

        String sql = "SELECT * FROM \"" + tableName.toLowerCase() + "\" WHERE " + whereClause;
        return jdbcTemplate.queryForList(sql, args);
    }

    /* ---------------- safety ---------------- */

    private void validateTableName(String name) {
        if (!SAFE_NAME.matcher(name).matches()) {
            throw new IllegalArgumentException("Invalid table name: " + name);
        }
    }

    private void validateColumnName(String name) {
        if (!SAFE_NAME.matcher(name).matches()) {
            throw new IllegalArgumentException("Invalid column name: " + name);
        }
    }

    /* ==================== DATA ==================== */

    public List<Map<String, Object>> fetch(
            String table,
            List<FilterRequest> filters,
            int page,
            int size
    ) {
        validate(table);

        StringBuilder sql = new StringBuilder("SELECT * FROM \"" + table.toLowerCase() + "\"");
        List<Object> params = new ArrayList<>();

        if (!filters.isEmpty()) {
            sql.append(" WHERE ");
            sql.append(filters.stream()
                    .map(f -> buildPredicate(f, params))
                    .collect(Collectors.joining(" AND ")));
        }

        sql.append(" LIMIT ? OFFSET ?");
        params.add(size);
        params.add(page * size);

        return jdbcTemplate.queryForList(sql.toString(), params.toArray());
    }

    /* ==================== METADATA ==================== */

    public List<String> listTables() {
        return jdbcTemplate.queryForList(
                "SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA='PUBLIC'",
                String.class
        );
    }

    public List<ColumnMeta> getColumns(String table) {
        validate(table);

        String sql = """
        SELECT 
            COLUMN_NAME,
            DATA_TYPE,
            DECLARED_DATA_TYPE,
            CHARACTER_MAXIMUM_LENGTH,
            NUMERIC_PRECISION,
            NUMERIC_SCALE
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = ?
        ORDER BY ORDINAL_POSITION
        """;

        return jdbcTemplate.query(
                sql,
                (rs, i) -> new ColumnMeta(
                        rs.getString("COLUMN_NAME").toLowerCase(),
                        rs.getString("DATA_TYPE"),
                        rs.getString("DECLARED_DATA_TYPE"),
                        rs.getInt("CHARACTER_MAXIMUM_LENGTH"),
                        rs.getInt("NUMERIC_PRECISION"),
                        rs.getInt("NUMERIC_SCALE")
                ),
                table.toLowerCase()
        );
    }

    /* ==================== HELPERS ==================== */

    private String buildPredicate(FilterRequest f, List<Object> params) {
        validate(f.getColumn());

        return switch (f.getOperator()) {
            case EQ -> f.getColumn() + " = ?";
            case NE -> f.getColumn() + " <> ?";
            case GT -> f.getColumn() + " > ?";
            case GTE -> f.getColumn() + " >= ?";
            case LT -> f.getColumn() + " < ?";
            case LTE -> f.getColumn() + " <= ?";
            case LIKE -> f.getColumn() + " LIKE ?";
        };
    }

    private void validate(String name) {
        if (!SAFE_NAME.matcher(name).matches()) {
            throw new IllegalArgumentException("Invalid identifier: " + name);
        }
    }
}
