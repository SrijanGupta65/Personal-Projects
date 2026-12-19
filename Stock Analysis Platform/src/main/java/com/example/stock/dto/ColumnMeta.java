package com.example.stock.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;

@Getter
@AllArgsConstructor
public class ColumnMeta {

    private String name;
    private String dataType;          // INTEGER, DECIMAL, VARCHAR
    private String declaredType;      // DECIMAL(18,4)
    private Integer length;           // varchar length
    private Integer precision;        // decimal precision
    private Integer scale;            // decimal scale
}
