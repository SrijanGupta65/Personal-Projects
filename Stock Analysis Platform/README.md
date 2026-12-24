# Stock Analysis Platform

**Goal:** Turn a spreadsheet of stock data and trading rules into an automated, explainable screener for a cash-secured put-selling strategy. The app pulls live data from Google Sheets, scores every stock against a rule set, and serves the ranked results through a REST API. Each score comes with a written reason, so a trader can see why a stock was recommended or rejected.

**Team:** Built with **5 industry professionals**, who supplied the strategy rules, the spreadsheet model and the review feedback behind the scoring logic.

> **Note:** This public version shows only a few of the platform’s algorithms. The rest are kept private for security and privacy reasons.

---

## By the numbers

| Measure | Value |
| --- | --- |
| Industry professionals collaborated with | 5 |
| REST endpoints | 14 |
| Qualifier checks per stock (pass/fail gates) | 4 |
| Weighted scoring factors per stock | 5 |
| Google Sheets refresh interval | every 5 minutes |
| Automatic re-analysis interval | every 3 minutes |
| Java source | about 2,100 lines across 33 files |
| Rules set from the spreadsheet, with no redeploy | caps, earnings buffer, minimum days to expiration |

Every analysis result is saved with a timestamp, so past recommendations can be reviewed later.

---

## Why it matters for a stock analyst

Screening a watchlist by hand means re-checking the same rules against every stock, every time the data changes. This platform takes over that repetitive work.

- **Less manual checking.** Every stock on the sheet is re-analyzed automatically every 3 minutes, so nobody has to open each row and test it against the rules.
- **Same rules, every time.** The caps, the earnings buffer and the scoring weights are applied identically to every stock. That removes the slips that creep in during a long manual review, such as missing an upcoming earnings date or going over a position limit.
- **Faster decisions.** Results are ranked by score, so an analyst can start with the best candidates and skip the ones that failed a gate.
- **Decisions you can defend.** Each result carries a written breakdown, so the analyst can check the logic, challenge it and explain it to a client or teammate.
- **Easy to tune.** Limits live in the `Configs` sheet, so the person who owns the strategy can change them without a developer or a redeploy.
- **A record to review.** Every result is saved with a timestamp, so past recommendations can be compared with what the market did later.
- **Fits existing habits.** Analysts keep working in the Google Sheet they already use. The app adds the automation and the API on top of it.

---

## What it does

1. **Ingests spreadsheet data.** It reads ranges from Google Sheets (a `Configs` range holding the strategy settings, and a `StockAnalysis` range holding one row per stock) on a schedule and at startup.
2. **Builds tables on the fly.** It infers a SQL type for each column and creates or refreshes an H2 table to match. The sheet layout can change without code changes.
3. **Analyzes each stock.** The put-selling strategy checks every stock against the configured limits, scores it, and picks a suggested option expiry date.
4. **Explains every decision.** Each result stores a `Reasoning` breakdown, such as `+0.75/0.75 - Earnings is 41 days away`, so no score is a black box.
5. **Stores and serves results.** Results are saved to the `analysis_result` table and exposed through REST endpoints, with Swagger UI for exploring the API.

## How the put-selling strategy scores a stock

Selling a put means collecting a premium in exchange for agreeing to buy the stock at a chosen strike price. The strategy looks for stocks where that trade has a good chance of working out.

**Qualifiers.** A stock must pass all four or it is rejected with a stated reason:

| Check | Fails when |
| --- | --- |
| Strategy cap | Total value invested exceeds the strategy-wide maximum |
| Per-stock cap | Value invested in this stock exceeds the per-stock maximum |
| Earnings timing | Earnings are missing, or fall inside the configured buffer (30 days by default) |
| Earnings date freshness | The earnings date is already in the past, so the sheet is stale |

**Scoring.** Stocks that qualify earn points on five factors:

| Factor | Max points | What earns points |
| --- | --- | --- |
| Earnings distance | 0.75 | Earnings are at least the configured number of days away |
| Option expiry | 0.25 | A third-Friday expiry at least 30 days out is available |
| Dividend | 1.0 | The yield is positive and the ex-dividend date falls after expiry (5% yield or more earns full points) |
| Price positioning | 1.0 | Price sits between the "protect gains" level and the buy/average midpoint, with a bonus for trading below the buy price |
| Strike distance | 0.25 | The suggested strike (midpoint of support and protect-gains, rounded up to the nearest 0.50) is more than 10% below the current price |

The final score is the points earned divided by the points available, shown as a percentage. A stock is **recommended** when the score is above zero and **not qualified** when it fails a gate.

## Architecture

```
Google Sheets ──► MultiSheetLoader ──► H2 (dynamic tables)
                                            │
          AnalysisScheduler (every 3 min)   ▼
                         └──────────► AnalysisService ──► PutSellStrategy
                                            │
                                            ▼
                                  analysis_result table ──► REST API / Swagger UI
```

| Layer | Package | Role |
| --- | --- | --- |
| Config | `config` | Google Sheets client, sheet list, startup validation, CORS |
| Ingestion | `bootstrap`, `service` | Startup loader, multi-sheet loader, SQL type resolver, numeric parsing |
| Data access | `repository`, `entity` | Dynamic-table repository and the `analysis_result` entity |
| Strategy | `strategy` | `StockAnalysisStrategy` interface and the `PutSellStrategy` implementation |
| Scheduling | `scheduler` | Re-runs the analysis every 3 minutes |
| API | `controller`, `dto`, `error`, `filter` | REST endpoints, a standard response envelope, global error handling, request IDs |

The strategy sits behind an interface, so new strategies can be added without changing the ingestion or API layers.

## Tech stack

Java 17, Spring Boot 3.2 (Web, JDBC, Data JPA, Validation), H2 database, Google Sheets API v4, springdoc OpenAPI (Swagger UI), Lombok, Maven, JUnit.

## REST API

All routes are under `/api`.

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/sheets/loadAll` | Load every configured sheet |
| POST | `/sheets/load` | Load one sheet by spreadsheet ID and range |
| POST | `/sheets/loadByName` | Load a configured sheet by name |
| POST | `/sheets/createAndLoad` | Create a table and load it from a sheet |
| GET | `/db/tables` | List tables |
| GET | `/db/table/{table}/columns` | Describe a table's columns |
| GET | `/db/table/{table}` | Read a whole table |
| GET | `/db/table/{table}/limit/{limit}` | Read the first N rows |
| GET | `/db/table/{table}/column` | Read selected columns |
| POST | `/db/table/{table}/query` | Query with filters |
| GET | `/stocks/analyze/{symbol}` | Analyze one stock |
| GET | `/stocks/analyze/table/{table}` | Analyze every stock in a table |
| GET | `/analysis/results` | All saved results |
| GET | `/analysis/results/{table}` | Saved results for one table |

## Getting started

**Requirements:** Java 17, Maven, and a Google service-account `credentials.json` with read access to your sheet. The credentials file is git-ignored, so keep it local and never commit it.

```bash
mvn spring-boot:run
```

Then open:

- Swagger UI: `http://localhost:8080/swagger-ui.html`
- H2 console: `http://localhost:8080/h2-console` (JDBC URL `jdbc:h2:file:./data/stocks`, user `sa`, no password)

To point the app at your own data, set the spreadsheet ID and ranges under `google.sheets.sheets` in `src/main/resources/application.yml`. The `Configs` range needs these keys: `PUT_SELL_STRATEGY_MAX_CAP`, `PUT_SELL_STRATEGY_MAX_CAP_PER_STOCK`, an earnings-date buffer, and `MIN_DAYS_TO_EXPIRATION`.

Example report query in the H2 console:

```sql
SELECT * FROM analysis_result WHERE table_name = 'stockanalysis';
```

## Roadmap

- Cache table metadata, add pagination and sorting
- Chat-friendly APIs
- Aggregation endpoints such as sum and average
- An endpoint to compare strategies side by side
- Move the remaining hardcoded thresholds into the `Configs` sheet
- Add unit tests for the strategy (the current test is a stub)
