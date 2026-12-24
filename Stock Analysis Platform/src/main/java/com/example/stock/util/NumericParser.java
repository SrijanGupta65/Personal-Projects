package com.example.stock.util;

import java.math.BigDecimal;

public final class NumericParser {

    private NumericParser() {
        // utility class
    }

    /**
     * Safely convert mixed spreadsheet values into BigDecimal.
     * Handles $, %, commas, blanks, N/A, -
     */
    public static BigDecimal toBigDecimal(Object value) {

        if (value == null) return null;

        String raw = value.toString().trim();

        if (raw.isBlank()
                || raw.equalsIgnoreCase("n/a")
                || raw.equalsIgnoreCase("-")) {
            return null;
        }

        // Remove currency symbols, commas, percentages
        raw = raw.replaceAll("[$,%]", "");
        raw = raw.replaceAll(",", "");

        try {
            return new BigDecimal(raw);
        } catch (NumberFormatException ex) {
            return null;
        }
    }
}
