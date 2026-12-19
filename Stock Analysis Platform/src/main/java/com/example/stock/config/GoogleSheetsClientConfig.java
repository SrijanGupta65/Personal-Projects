package com.example.stock.config;

import com.google.api.client.googleapis.javanet.GoogleNetHttpTransport;
import com.google.api.client.json.jackson2.JacksonFactory;
import com.google.api.services.sheets.v4.Sheets;
import com.google.api.services.sheets.v4.SheetsScopes;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.io.InputStream;
import java.util.Collections;

@Configuration
public class GoogleSheetsClientConfig {

    private static final String APPLICATION_NAME = "Stock Analysis App";

    @Bean
    public Sheets sheetsService() throws Exception {
        // Load credentials from classpath
        InputStream in = getClass().getClassLoader().getResourceAsStream("credentials.json");
        if (in == null) {
            throw new IllegalStateException("Cannot find credentials.json in classpath");
        }
        var credentials = com.google.api.client.googleapis.auth.oauth2.GoogleCredential
                .fromStream(in)
                .createScoped(Collections.singleton(SheetsScopes.SPREADSHEETS));

        return new Sheets.Builder(
                GoogleNetHttpTransport.newTrustedTransport(),
                JacksonFactory.getDefaultInstance(),
                credentials
        )
                .setApplicationName(APPLICATION_NAME)
                .build();
    }
}
