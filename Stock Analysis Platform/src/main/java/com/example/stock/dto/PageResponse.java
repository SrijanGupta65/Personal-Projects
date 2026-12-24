package com.example.stock.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;

import java.util.List;
import java.util.Map;

@Getter
@AllArgsConstructor
public class PageResponse {
    private List<Map<String, Object>> data;
    private int page;
    private int size;
}
