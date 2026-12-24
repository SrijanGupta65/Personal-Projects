package com.example.stock.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;

import java.time.Instant;

@Getter
@AllArgsConstructor
public class ApiMeta {

    private String requestId;
    private Instant timestamp;

    public static ApiMeta now(String requestId) {
        return new ApiMeta(requestId, Instant.now());
    }
}
