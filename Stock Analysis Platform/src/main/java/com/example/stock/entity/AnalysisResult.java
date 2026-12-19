package com.example.stock.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.LocalDateTime;

@Entity
@Table(name = "analysis_result")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
public class AnalysisResult {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String stockSymbol;
    private boolean qualified;
    private String failureReason;
    private double score;
    private boolean recommended;
    private String recommendationReason;
    private String status;
    private String expiryDate;

    private String tableName;

    private LocalDateTime analyzedAt;
}
