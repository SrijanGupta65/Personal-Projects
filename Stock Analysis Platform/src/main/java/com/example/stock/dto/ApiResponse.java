package com.example.stock.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;

@Getter
@AllArgsConstructor
public class ApiResponse<T> {

    private boolean success;
    private T data;
    private ApiError error;
    private ApiMeta meta;

    public static <T> ApiResponse<T> success(T data, String requestId) {
        return new ApiResponse<>(
                true,
                data,
                null,
                ApiMeta.now(requestId)
        );
    }

    public static ApiResponse<?> failure(ApiError error, String requestId) {
        return new ApiResponse<>(
                false,
                null,
                error,
                ApiMeta.now(requestId)
        );
    }
}
