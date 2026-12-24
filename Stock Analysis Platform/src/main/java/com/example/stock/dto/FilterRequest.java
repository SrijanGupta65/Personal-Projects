package com.example.stock.dto;

import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
public class FilterRequest {
    private String column;
    private Operator operator;
    private String value;

    public enum Operator {
        EQ, NE, GT, GTE, LT, LTE, LIKE
    }
}
