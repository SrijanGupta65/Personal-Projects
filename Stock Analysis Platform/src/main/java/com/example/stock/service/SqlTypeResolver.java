package com.example.stock.service;

import java.util.List;

public final class SqlTypeResolver {

    private SqlTypeResolver() {}

    public static String resolveColumnType(List<Object> samples) {

        boolean hasDecimal = false;
        boolean hasInteger = false;
        boolean hasDateTime = false;

        for (Object obj : samples) {
            if (obj == null) continue;

            String value = obj.toString().trim();
            if (value.isBlank()) continue;

            if (isDateTime(value)) {
                hasDateTime = true;
            } else if (isDecimal(value)) {
                hasDecimal = true;
            } else if (isInteger(value)) {
                hasInteger = true;
            } else {
                // Non-numeric → string column
                return "VARCHAR(255)";
            }
        }

        if (hasDateTime && !(hasDecimal || hasInteger)) {
            return "TIMESTAMP";
        }

        if (hasDecimal) {
            return "DECIMAL(18,6)";
        }

        if (hasInteger) {
            return "BIGINT";
        }

        return "VARCHAR(255)";
    }

    private static boolean isInteger(String v) {
        return v.matches("-?\\d+");
    }

    private static boolean isDecimal(String v) {
        return v.matches("-?\\d+\\.\\d+");
    }

    private static boolean isDateTime(String v) {
        return v.matches(
                "\\d{4}-\\d{2}-\\d{2}.*"
        );
    }
}
