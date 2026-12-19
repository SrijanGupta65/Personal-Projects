package com.example.stock.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;

import java.util.Map;

@Getter
@AllArgsConstructor
public class ApiError {

    private String code;              // e.g. DATABASE_ERROR
    private String message;           // UI-safe message
    private Map<String, String> details; // field → message

    public static ApiError generic() {
        return new ApiError(
                "INTERNAL_ERROR",
                "Something went wrong. Please try again later.",
                null
        );
    }

    public static ApiError database() {
        return new ApiError(
                "DATABASE_ERROR",
                "Unable to process request at this time.",
                null
        );
    }

    public static ApiError validation(Map<String, String> details) {
        return new ApiError(
                "VALIDATION_ERROR",
                "Invalid request parameters.",
                details
        );
    }
}
