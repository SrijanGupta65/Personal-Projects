package com.example.stock.strategy;

import com.example.stock.repository.DynamicTableRepository;
import com.example.stock.util.NumericParser;
import lombok.Getter;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.DayOfWeek;
import java.time.LocalDate;
import java.time.YearMonth;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.Map;

@Component
public class PutSellStrategy implements StockAnalysisStrategy {

    private final DynamicTableRepository dynamicRepo;

    public PutSellStrategy(DynamicTableRepository dynamicRepo) {
        this.dynamicRepo = dynamicRepo;
    }

    /* ================= CONFIG ================= */

    private static final String CONFIG_TABLE = "CONFIGS";
    private static final String STOCK_TABLE = "STOCKANALYSIS"; // normalized table name

    //hardcoded values get them from confits table
    //private BigDecimal MAX_CAP_STRATEGY;
    private BigDecimal MAX_CAP_PER_STOCK;
    private BigDecimal MAX_CAP_STRATEGY;

    private Integer EARNINGS_DATE_THRESHOLD_DAYS;
    private Integer MIN_DAYS_TO_EXPIRATION;

    private BigDecimal valueInvested;
    private BigDecimal valueInvestedPerStock;

    private BigDecimal dividend;

    // Data-driven values
    private LocalDate exDividendDate;

    private BigDecimal buyPrice;
    private BigDecimal avgPrice;
    private BigDecimal support;
    private BigDecimal sellProtectGainsPrice;
    private LocalDate earningDate;

    @Getter
    private String qualificationFailureReason;

    private final LocalDate today = LocalDate.now();

    @Getter
    String stockSymbol;

    private Reasoning reasoning;

    /* ================= PUBLIC API ================= */


    @Override
    public StrategyAnalysisResult analyzeStock(String stockSymbol) {

        // to avoid stock value leakage
        this.earningDate = null;
        this.exDividendDate = null;
        this.dividend = null;
        this.buyPrice = null;
        this.avgPrice = null;
        this.support = null;
        this.sellProtectGainsPrice = null;
        //this.MAX_CAP_PER_STOCK = null;
        //this.MAX_CAP_STRATEGY = null;
        this.reasoning = new Reasoning();

        StrategyAnalysisResult result = new StrategyAnalysisResult();


        // load stock analysis
        Map<String, Object> stockRow = loadStock(stockSymbol);
        if (stockRow == null) {
            return result.notFound(stockSymbol);
        }

        //load configs table
        loadConfig();



        if (MAX_CAP_STRATEGY == null || MAX_CAP_PER_STOCK == null ||
                EARNINGS_DATE_THRESHOLD_DAYS == null || MIN_DAYS_TO_EXPIRATION == null ||
                valueInvested == null || valueInvestedPerStock == null) {
            return result.configurationsNotFound();
        }


        /* ----------------------Parse google sheets values---------------------------*/

        DateTimeFormatter formatter = DateTimeFormatter.ofPattern("MMM [d][dd], yy");

        String earningsDateString = getCleanString(stockRow, "earnings_date");
        if (earningsDateString != null) {
            this.earningDate = LocalDate.parse(earningsDateString, formatter);
        }

        String exDividendDateString = getCleanString(stockRow, "ex_dividend_date");
        if (exDividendDateString != null) {
            this.exDividendDate = LocalDate.parse(exDividendDateString, formatter);
        }



        //this.MAX_CAP_PER_STOCK = getBigDecimal(configRow, "")
        this.buyPrice = getBigDecimal(stockRow, "buy");
        this.avgPrice = getBigDecimal(stockRow, "average");
        this.sellProtectGainsPrice = getBigDecimal(stockRow, "sell_protect");
        this.support = getBigDecimal(stockRow, "support");

        BigDecimal price = getBigDecimal(stockRow, "price");

        String yield = getCleanString(stockRow, "dividend_yield");
        if (yield != null && !yield.isEmpty() && !yield.equalsIgnoreCase("N/A")) {
            this.dividend = new BigDecimal(yield.replace("%", ""));
        } else {
            this.dividend = null;
        }




        calculateScore(price, result);

        double score = result.getScore() * 100;

        if (score == 0){
            StrategyAnalysisResult finalResult = result.notQualified(stockSymbol, qualificationFailureReason);
            finalResult.setReasoning(reasoning);
            return finalResult;
        }

        StrategyAnalysisResult finalResult = score > 0
                ? result.recommended(stockSymbol, score)
                : result.notRecommended(stockSymbol, score);
        finalResult.setReasoning(reasoning);
        return finalResult;
    }

    /* ================= SCORING ================= */

    private void calculateScore(BigDecimal currentPrice, StrategyAnalysisResult result) {

        double stockScore = 0;
        double totalScore = 0;

        /* ------------Qualifiers------------- */

        // TODO: both of these are hardcoded values
        if (valueInvested.compareTo(MAX_CAP_STRATEGY) > 0) {
            qualificationFailureReason = FailureReason.STRATEGY_CAP_EXCEEDED.message();
            return;
        }

        stockScore += 1;
        totalScore += 1;
        reasoning.setStrategyCapQualifier("+1.0/1.0 - Strategy investment cap not exceeded");

        // TODO: both of these are hard coded
        if (valueInvestedPerStock.compareTo(MAX_CAP_PER_STOCK) > 0) {
            qualificationFailureReason = FailureReason.STOCK_CAP_EXCEEDED.message();
            return;
        }

        stockScore += 1;
        totalScore += 1;
        reasoning.setStockCapQualifier("+1.0/1.0 - Per-stock investment cap not exceeded");

        // converting earnind date from String to LocalDate
        // Todo add a seperate check for earnings date == null to send a different failure reason than EARNINGS_TOO_SOON
        if (earningDate == null || (earningDate.isAfter(today) && earningDate.isBefore(today.plusDays(EARNINGS_DATE_THRESHOLD_DAYS)))) {
            qualificationFailureReason =  FailureReason.EARNINGS_TOO_SOON.message();
            return;
        }

        stockScore += 1;
        totalScore += 1;
        reasoning.setEarningsTimingQualifier("+1.0/1.0 - Earnings date is not too soon (>= 30 days away)");

        if (earningDate.isBefore(today)) {
            qualificationFailureReason =  FailureReason.EARNINGS_NOT_UPDATED.message();
            return;
        }

        stockScore += 1;
        totalScore += 1;
        reasoning.setEarningsUpdateQualifier("+1.0/1.0 - Earnings date is updated (in the future)");



        /* ------------Scoring-------------------- */

        /* Earnings distance */
        totalScore += 0.75;
        if (earningDate != null && earningDate.toEpochDay() - today.toEpochDay() >= EARNINGS_DATE_THRESHOLD_DAYS) {
            stockScore += 0.75;
            reasoning.setEarningsDistance("+0.75/0.75 - Earnings is " + (earningDate.toEpochDay() - today.toEpochDay()) + " days away");
        } else {
            reasoning.setEarningsDistance("+0.0/0.75 - Earnings is less than 30 days away");
        }

        //Todo this scoring check would always be valid and 0.25 each time.
        /* Expiry */

        LocalDate expiryDate = findExpirationDate();
        totalScore += 0.25;
        if (expiryDate!= null) {
            if (Math.abs(expiryDate.toEpochDay() - today.toEpochDay()) >= 30) {
                result.setExpiryDate(expiryDate.toString());
                stockScore += 0.25;
                reasoning.setOptionExpiry("+0.25/0.25 - Expiry date is " + expiryDate + " (>= 30 days away)");
            } else {
                result.setExpiryDate("Before " + (earningDate != null ? earningDate : "earnings date"));
                expiryDate = earningDate;
                reasoning.setOptionExpiry("+0.0/0.25 - Expiry is less than 30 days away");
            }
        } else {
            reasoning.setOptionExpiry("+0.0/0.25 - No valid expiry date found");
        }

        //
        /* Dividend */
        if (dividend != null && dividend.signum() > 0 && expiryDate != null && exDividendDate != null && exDividendDate.isAfter(expiryDate)){

            double dividendPoints;
            if (dividend.compareTo(BigDecimal.valueOf(5)) >= 0) {
                dividendPoints = 1;
                stockScore += 1;
            } else {
                dividendPoints = dividend
                        .divide(BigDecimal.valueOf(5), 4, RoundingMode.CEILING)
                        .doubleValue();
                stockScore += dividendPoints;
            }
            totalScore += 1;
            reasoning.setDividendYield("+" + dividendPoints + "/1.0 - Dividend yield " + dividend + "% (ex-dividend after expiry)");
        } else {
            reasoning.setDividendYield("No qualifying dividend");
        }



        // make it better efficiecy
        /* Price positioning */
        totalScore += 1;
        double pricePoints = 0;
        String priceReason = "+0.0/1.0 - Price not in acceptable range";

        if (currentPrice != null && buyPrice != null && avgPrice != null && sellProtectGainsPrice != null) {
            BigDecimal avg = buyPrice.add(avgPrice)
                    .divide(BigDecimal.valueOf(2), RoundingMode.HALF_UP);

            if (currentPrice.compareTo(avg) < 0 &&
                    currentPrice.compareTo(sellProtectGainsPrice) > 0) {
                pricePoints = 0.75;
                priceReason = "+0.75/1.0 - Price (" + currentPrice + ") is between protect gains (" + sellProtectGainsPrice + ") and avg (" + avg + ")";
                stockScore += 0.75;

                if (currentPrice.compareTo(buyPrice) < 0) {
                    pricePoints += 0.25;
                    priceReason = "+" + pricePoints + "/1.0 - Price is between protect gains and avg, and below buy price (" + buyPrice + ")";
                    stockScore += 0.25;
                }
            }
        }
        reasoning.setPricePositioning(priceReason);

        /* Strike distance */
        totalScore += 0.25;
        String strikeReason = "+0.0/0.25 - Strike distance less than 10%";

        if (currentPrice != null && support != null && sellProtectGainsPrice != null) {
            BigDecimal strike = support.add(sellProtectGainsPrice)
                    .divide(BigDecimal.valueOf(2), RoundingMode.HALF_UP);

            strike = ceilToIncrement(strike, BigDecimal.valueOf(0.5));

            BigDecimal distancePct = currentPrice
                    .subtract(strike)
                    .multiply(BigDecimal.valueOf(100))
                    .divide(currentPrice, RoundingMode.HALF_UP);

            if (distancePct.compareTo(BigDecimal.valueOf(10)) > 0) {
                strikeReason = "+0.25/0.25 - Strike (" + strike + ") is " + distancePct + "% below current price (" + currentPrice + ")";
                stockScore += 0.25;
            } else {
                strikeReason = "+0.0/0.25 - Strike distance only " + distancePct + "%";
            }
        } else {
            strikeReason = "+0.0/0.25 - Missing data for strike calculation";
        }
        reasoning.setStrikeDistance(strikeReason);

        /* Dividend Timing Check
        if (dividend != null && exDividendDate != null && exDividendDate.isAfter(today.plusDays(30))){
            stockScore += 1;
            totalScore += 1;
        } */

        // TODO: dont do this.
        result.setScore(stockScore / totalScore);
    }

    /* ================= HELPERS ================= */

    //Todo start from earning date month rather than today
    // Returns the closest third friday to the earnings date
    private LocalDate findExpirationDate() {
        if (earningDate == null) {
            return null;
        }
        // if the earning date is 2 months away, it should stillreturn the closest one to today so 1 month
        LocalDate latest = null;
        YearMonth m = YearMonth.from(today).minusMonths(1);
        YearMonth end = YearMonth.from(earningDate);

        while (!m.isAfter(end)) {
            LocalDate thirdFriday = getThirdFriday(m);
            if (thirdFriday.isBefore(earningDate)) {
                latest = thirdFriday;
            }
            m = m.plusMonths(1);
        }

        if (latest != null &&
                latest.toEpochDay() - today.toEpochDay() >= MIN_DAYS_TO_EXPIRATION) {
            return latest;
        }

        return null;
    }

    private LocalDate getThirdFriday(YearMonth ym) {
        LocalDate d = ym.atDay(1);
        while (d.getDayOfWeek() != DayOfWeek.FRIDAY) {
            d = d.plusDays(1);
        }
        return d.plusWeeks(2);
    }

    private BigDecimal ceilToIncrement(BigDecimal value, BigDecimal inc) {
        if (value == null || inc == null) {
            return null;
        }
        return value.divide(inc, 0, RoundingMode.CEILING).multiply(inc);
    }

    private String getCleanString(Map<String, Object> row, String key) {
        Object value = row.get(key);
        if (value == null) return null;

        String str = value.toString().trim();
        if (str.isEmpty() || str.equalsIgnoreCase("#N/A") || str.equalsIgnoreCase("N/A")) {
            return null;
        }

        return str;
    }

    private BigDecimal getBigDecimal(Map<String, Object> row, String key) {
        Object value = row.get(key);
        if (value == null) return null;

        String str = value.toString().trim();
        if (str.isEmpty() || str.equalsIgnoreCase("#N/A")) {
            return null;
        }

        return NumericParser.toBigDecimal(value);
    }

    /* ================= DATA ACCESS ================= */

    private Map<String, Object> loadStock(String symbol) {

        List<Map<String, Object>> rows =
                dynamicRepo.findByColumn(STOCK_TABLE, "symbol", symbol);

        return rows.isEmpty() ? null : rows.get(0);
    }

    private void loadConfig() {

        List<Map<String, Object>> rows =
                dynamicRepo.findAll(CONFIG_TABLE);

        for (Map<String, Object> row : rows) {
            String key = (String) row.get("db_table_name");
            Object value = row.get("table_header");

            if ("PUT_SELL_STRATEGY_MAX_CAP".equals(key) && value != null) {
                this.MAX_CAP_STRATEGY = new BigDecimal(value.toString());
            }

            else if ("PUT_SELL_STRATEGY_MAX_CAP_PER_STOCK".equals(key) && value != null) {
                this.MAX_CAP_PER_STOCK = new BigDecimal(value.toString());
            }

            else if ("EARNINGS_DATE_THRESHOLD_DAYS".equals(key) && value != null) {
                this.EARNINGS_DATE_THRESHOLD_DAYS = Integer.parseInt(value.toString());
            }

            else if ("MIN_DAYS_TO_EXPIRATION".equals(key) && value != null) {
                this.MIN_DAYS_TO_EXPIRATION = Integer.parseInt(value.toString());
            }

            else if ("VALUE_INVESTED".equals(key) && value != null) {
                this.valueInvested = new BigDecimal(value.toString());
            }

            else if ("VALUE_INVESTED_PER_STOCK".equals(key) && value != null) {
                this.valueInvestedPerStock = new BigDecimal(value.toString());
            }
        }
    }




    /* ================= QUALIFICATION ================= */

    private enum FailureReason {
        STRATEGY_CAP_EXCEEDED("Strategy investment cap exceeded"),
        STOCK_CAP_EXCEEDED("Per-stock investment cap exceeded"),
        EARNINGS_TOO_SOON("Earnings date within 31 days"),
        EARNINGS_NOT_UPDATED("Earnings date not updated");

        private final String msg;

        FailureReason(String msg) {
            this.msg = msg;
        }

        public String message() {
            return msg;
        }
    }
}
