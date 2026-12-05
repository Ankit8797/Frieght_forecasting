# Data dictionary (v2 package)

Row timing: a row labelled month t / date d contains only information available at the END of that period.
Columns starting with `y_` are targets; they are never listed in `feature_sets.json`.

## D1_bdi_monthly_features.csv

| column | description |
|---|---|
| `month` | As-of month YYYY-MM (index) |
| `asof_date` | Last calendar day of the row's month (information cut-off) |
| `bdi_close` | BDI month-end close (as of month t) |
| `bdi_log` | ln(bdi_close) |
| `bdi_lr1` | k-month log return of BDI month-end close, ln(close_t / close_{t-k}) |
| `bdi_lr3` | k-month log return of BDI month-end close, ln(close_t / close_{t-k}) |
| `bdi_lr6` | k-month log return of BDI month-end close, ln(close_t / close_{t-k}) |
| `bdi_lr12` | k-month log return of BDI month-end close, ln(close_t / close_{t-k}) |
| `bdi_lr1_lag1` | 1-month BDI log return, lagged k months |
| `bdi_lr1_lag2` | 1-month BDI log return, lagged k months |
| `bdi_lr1_lag3` | 1-month BDI log return, lagged k months |
| `bdi_ma3_gap` | ln(close_t / k-month trailing mean of close) - distance from moving average |
| `bdi_ma12_gap` | ln(close_t / k-month trailing mean of close) - distance from moving average |
| `bdi_vol6` | Std-dev of 1-month BDI log returns over the trailing k months |
| `bdi_vol12` | Std-dev of 1-month BDI log returns over the trailing k months |
| `bdi_dd_12m` | ln(close / trailing-12-month max close) - drawdown from 12m high (<=0) |
| `bdi_rise_12m` | ln(close / trailing-12-month min close) - rise from 12m low (>=0) |
| `brent_log` | ln(monthly mean Brent) |
| `brent_lr1` | k-month log change of monthly mean Brent |
| `brent_lr3` | k-month log change of monthly mean Brent |
| `brent_lr6` | k-month log change of monthly mean Brent |
| `brent_vol` | Within-month std-dev of daily Brent % changes |
| `brent_ma12_gap` | ln(Brent / trailing-12-month mean Brent) |
| `brent_wti_spread` | Brent minus WTI monthly mean (USD/bbl) |
| `usd_inr` | Monthly mean INR per USD |
| `usd_inr_lr1` | k-month log change of monthly mean INR per USD (positive = rupee weaker) |
| `usd_inr_lr3` | k-month log change of monthly mean INR per USD (positive = rupee weaker) |
| `usd_inr_lr12` | k-month log change of monthly mean INR per USD (positive = rupee weaker) |
| `month_sin` | Cyclical encoding of calendar month |
| `month_cos` | Cyclical encoding of calendar month |
| `monsoon_season` | 1 for Jun-Sep (SW monsoon) - domain assumption about port/weather impact |
| `bob_cyclone_season` | 1 for Oct-Dec (main Bay of Bengal cyclone season) - domain assumption |
| `imf_coal_australia_newcastle_usd_t_log` | ln(IMF price), shifted by the IMF publication lag (default 1 month) - NaN after IMF coverage ends |
| `imf_coal_australia_newcastle_usd_t_lr3` | 3-month log change of the lagged IMF price |
| `imf_coal_south_africa_usd_t_log` | ln(IMF price), shifted by the IMF publication lag (default 1 month) - NaN after IMF coverage ends |
| `imf_coal_south_africa_usd_t_lr3` | 3-month log change of the lagged IMF price |
| `imf_iron_ore_62fe_china_cfr_usd_t_log` | ln(IMF price), shifted by the IMF publication lag (default 1 month) - NaN after IMF coverage ends |
| `imf_iron_ore_62fe_china_cfr_usd_t_lr3` | 3-month log change of the lagged IMF price |
| `imf_maize_us_gulf_usd_t_log` | ln(IMF price), shifted by the IMF publication lag (default 1 month) - NaN after IMF coverage ends |
| `imf_maize_us_gulf_usd_t_lr3` | 3-month log change of the lagged IMF price |
| `imf_wheat_us_hrw_usd_t_log` | ln(IMF price), shifted by the IMF publication lag (default 1 month) - NaN after IMF coverage ends |
| `imf_wheat_us_hrw_usd_t_lr3` | 3-month log change of the lagged IMF price |
| `imf_soybeans_us_usd_t_log` | ln(IMF price), shifted by the IMF publication lag (default 1 month) - NaN after IMF coverage ends |
| `imf_soybeans_us_usd_t_lr3` | 3-month log change of the lagged IMF price |
| `imf_rice_thai_5pct_usd_t_log` | ln(IMF price), shifted by the IMF publication lag (default 1 month) - NaN after IMF coverage ends |
| `imf_rice_thai_5pct_usd_t_lr3` | 3-month log change of the lagged IMF price |
| `imf_urea_us_gulf_usd_st_log` | ln(IMF price), shifted by the IMF publication lag (default 1 month) - NaN after IMF coverage ends |
| `imf_urea_us_gulf_usd_st_lr3` | 3-month log change of the lagged IMF price |
| `imf_dap_us_gulf_usd_t_log` | ln(IMF price), shifted by the IMF publication lag (default 1 month) - NaN after IMF coverage ends |
| `imf_dap_us_gulf_usd_t_lr3` | 3-month log change of the lagged IMF price |
| `imf_potash_vancouver_usd_t_log` | ln(IMF price), shifted by the IMF publication lag (default 1 month) - NaN after IMF coverage ends |
| `imf_potash_vancouver_usd_t_lr3` | 3-month log change of the lagged IMF price |
| `wb_coal_australia_log` | log World Bank Australian coal price (USD/t) of the PREVIOUS month (published early this month) |
| `wb_coal_australia_lr3` | 3-month log change of that lagged series |
| `wb_coal_south_africa_log` | log World Bank South African coal price (USD/t), previous month |
| `wb_coal_south_africa_lr3` | 3-month log change of that lagged series |
| `wb_iron_ore_log` | log World Bank iron ore price (62% Fe fines CFR China, USD/dmtu label), previous month |
| `wb_iron_ore_lr3` | 3-month log change of that lagged series |
| `wb_coal_aus_sa_logspread` | wb_coal_australia_log minus wb_coal_south_africa_log (different benchmark definitions; see QUALITY_REPORT) |
| `y_bdi_close_next` | TARGET: BDI month-end close of month t+1 |
| `y_lr1` | TARGET: ln(close_{t+1} / close_t) |
| `y_lr3` | TARGET: ln(close_{t+3} / close_t) |
| `y_up1` | TARGET: 1 if next-month close is higher than this month, else 0 |
| `split` | Default chronological split: train <=2019-12, val 2020-01..2022-12, test >=2023-01, inference = no target yet |
| `bdi_close_verified` | True if bdi_close is confirmed by an independent source (filter on this for strict training) |
| `bdi_close_source` | Where the month-end BDI close comes from (daily_A, daily_B, investing_monthly) |
| `bdi_close_verification` | Which independent sources agree with the close (e.g. B+A, B+INV, INV_only) |
| `wb_sa_coal_ref_month_is_estimate` | Metadata: the South African coal value carried in this row is a World Bank estimate |
| `wb_iron_ore_lr3_uses_contract_era` | Metadata: the 3-month change window reaches back before 2006, when iron ore was an annual contract price |

## D1m_bdi_monthly_master.csv

| column | description | unit | source |
|---|---|---|---|
| `month` | Calendar month (index) | - | - |
| `bdi_close` | Baltic Dry Index, LAST trading day of the month. Canonical, always-available target series. | index pts | B daily >=2006-02, A daily before, investing.com monthly for months without daily data |
| `bdi_close_source` | Which source supplied bdi_close: daily_A | daily_B | investing_monthly | - | pipeline |
| `bdi_close_verified` | True when at least one INDEPENDENT source agrees with bdi_close within 0.5% | bool | pipeline |
| `bdi_close_verification` | Sources agreeing, e.g. 'B+INV', 'B+A+INV', 'A_only', 'INV_only' | - | pipeline |
| `bdi_daily_complete` | True when the daily file covers the whole month (intramonth stats valid) | bool | pipeline |
| `bdi_mean` | Mean of daily BDI in the month (complete daily months only, else NaN) | index pts | daily BDI |
| `bdi_min` | Minimum daily BDI in the month (complete months only) | index pts | daily BDI |
| `bdi_max` | Maximum daily BDI in the month (complete months only) | index pts | daily BDI |
| `bdi_std` | Std-dev of daily BDI in the month (complete months only) | index pts | daily BDI |
| `bdi_obs_days` | Number of daily observations in the month (complete months only) | count | daily BDI |
| `bdi_inv_open` | investing.com monthly open (NaN when bar is degenerate) | index pts | investing.com |
| `bdi_inv_high` | investing.com monthly high (NaN when bar is degenerate) | index pts | investing.com |
| `bdi_inv_low` | investing.com monthly low (NaN when bar is degenerate) | index pts | investing.com |
| `bdi_ohlc_suspect` | True when investing.com open=high=low=close (implausible; 2026-09) | bool | pipeline |
| `brent_avg` | Mean of daily Brent spot over the month - bunker-fuel cost proxy | USD/bbl | EIA |
| `brent_end` | Last daily Brent spot in the month | USD/bbl | EIA |
| `brent_vol` | Std-dev of daily Brent % changes within the month | ratio | EIA |
| `brent_obs_days` | Daily Brent observations in the month | count | EIA |
| `wti_avg` | WTI monthly mean (supplied only as monthly; raw daily not provided) | USD/bbl | EIA via supplied master |
| `henryhub_avg` | Henry Hub gas monthly mean (supplied only as monthly) | USD/MMBtu | EIA via supplied master |
| `usd_inr_avg` | Monthly mean INR per USD | INR/USD | Fed H.10 |
| `usd_inr_end` | Last daily INR per USD in the month | INR/USD | Fed H.10 |
| `imf_all_commodity_index_2016_100` | IMF all-commodity price index | index, 2016=100 | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_base_metals_index_2016_100` | IMF base-metals price index | index, 2016=100 | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_fertilizer_index_2016_100` | IMF fertilizer price index | index, 2016=100 | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_fuel_energy_index_2016_100` | IMF fuel (energy) price index | index, 2016=100 | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_coal_price_index_2016_100` | IMF coal price index | index, 2016=100 | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_aluminum_usd_t` | Aluminium | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_coal_australia_newcastle_usd_t` | Thermal coal, Newcastle/Port Kembla FOB - Australia -> India route cargo | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_coal_south_africa_usd_t` | Thermal coal, Richards Bay FOB - closest available proxy for Mozambique coal | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_copper_usd_t` | Copper | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_iron_ore_62fe_china_cfr_usd_t` | Iron ore 62% Fe, CFR China (annual step prices before 2008-12) | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_maize_us_gulf_usd_t` | Maize, US Gulf - US -> India route cargo | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_lng_japan_usd_mmbtu` | LNG, Japan import | USD/MMBtu | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_brent_imf_usd_bbl` | Brent crude, IMF monthly (EIA daily-derived `brent_avg` is preferred) | USD/bbl | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_dubai_crude_usd_bbl` | Dubai crude | USD/bbl | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_wti_crude_usd_bbl` | WTI crude, IMF monthly | USD/bbl | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_palm_oil_usd_t` | Palm oil | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_rice_thai_5pct_usd_t` | Rice, Thailand 5% broken | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_soybean_meal_usd_t` | Soybean meal | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_soybean_oil_usd_t` | Soybean oil | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_soybeans_us_usd_t` | Soybeans, US | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_sugar_free_market_usc_lb` | Sugar, free market | US cents/lb | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_wheat_us_hrw_usd_t` | Wheat, US HRW | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_urea_us_gulf_usd_st` | Urea, US Gulf (per SHORT ton); frozen feed masked after 2024-10 | USD/short ton | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_potash_vancouver_usd_t` | Potash, FOB Vancouver (starts 2003; often flat = contract pricing) | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_dap_us_gulf_usd_t` | DAP fertiliser, US Gulf | USD/t | IMF Primary Commodity Prices (newer vintage, file 03) |
| `imf_stale_cols` | Semicolon list of IMF columns whose value repeats the previous month (>=3 identical, from 2009) | - | pipeline |
| `imf_stepwise_pricing_era` | True before 2009-01: several IMF series (iron ore, coal, potash) are annual/contract step prices | bool | pipeline |

## D2_bdi_daily_master.csv

| column | description | unit | source |
|---|---|---|---|
| `date` | BDI trading day (index) | - | - |
| `bdi` | Baltic Dry Index daily close | index pts | B 2006-02-23+, A before (holiday fill-forwards removed) |
| `source` | A_1985_2006 or B_2006_2026 | - | pipeline |
| `brent_usd_bbl` | Last known Brent spot on/before the date (<= 7 days old, as-of join, no look-ahead) | USD/bbl | EIA |
| `usd_inr` | Last known INR per USD on/before the date (<= 7 days old) | INR/USD | Fed H.10 |
| `bdi_logret_1d` | ln(bdi_t / bdi_{t-1}) between consecutive BDI trading days | log-return | derived |

## D3a_proxy_daily_features.csv

| column | description |
|---|---|
| `date` | Row date (index) |
| `bdry_freight_etf` | Breakwave Dry Bulk Shipping ETF close, USD (dry-bulk freight-futures proxy; NOT the BDI and NOT a route freight rate) |
| `star_bulk` | Star Bulk Carriers close, USD (US-listed dry-bulk shipping equity) |
| `genco` | Genco Shipping & Trading close, USD (US-listed dry-bulk shipping equity) |
| `diana_shipping` | Diana Shipping close, USD (US-listed dry-bulk shipping equity) |
| `great_eastern_shipping` | Great Eastern Shipping close, INR (NSE-listed) |
| `shipping_corp_india` | Shipping Corporation of India close, INR (NSE-listed) |
| `adani_ports` | Adani Ports and SEZ close, INR (NSE-listed) |
| `nifty50` | Nifty 50 index close |
| `brent` | Brent crude close, USD/bbl (exact ticker not documented in the supplied file) |
| `heating_oil` | Heating oil close, USD/gal (exact ticker not documented; common fuel-cost proxy) |
| `coal_api2` | API2 coal close, USD/t (exact ticker not documented; real observations end 2025-12-26) |
| `iron_ore_62` | Iron ore 62% Fe close, USD/t (exact ticker not documented) |
| `wheat` | Wheat futures close (values consistent with US cents per bushel; unit not documented) |
| `corn` | Corn futures close (values consistent with US cents per bushel; unit not documented) |
| `soybean` | Soybean futures close (values consistent with US cents per bushel; unit not documented) |
| `usd_inr` | INR per USD |
| `aud_usd` | USD per AUD |
| `usd_idr` | IDR per USD |
| `usd_rub` | RUB per USD |
| `dxy` | US dollar index |
| `stale_row` | True if every US-listed non-BDRY series repeats the previous row (suspect stale prints) |
| `n_ffilled_cols` | How many non-BDRY series were carried forward (max 3 rows) because their own market was closed |
| `bdry_freight_etf_lr5d` | Log return of bdry_freight_etf over 5 trading days (known at the row's close) |
| `bdry_freight_etf_lr20d` | Log return of bdry_freight_etf over 20 trading days (known at the row's close) |
| `star_bulk_lr5d` | Log return of star_bulk over 5 trading days (known at the row's close) |
| `star_bulk_lr20d` | Log return of star_bulk over 20 trading days (known at the row's close) |
| `genco_lr5d` | Log return of genco over 5 trading days (known at the row's close) |
| `genco_lr20d` | Log return of genco over 20 trading days (known at the row's close) |
| `diana_shipping_lr5d` | Log return of diana_shipping over 5 trading days (known at the row's close) |
| `diana_shipping_lr20d` | Log return of diana_shipping over 20 trading days (known at the row's close) |
| `great_eastern_shipping_lr5d` | Log return of great_eastern_shipping over 5 trading days (known at the row's close) |
| `great_eastern_shipping_lr20d` | Log return of great_eastern_shipping over 20 trading days (known at the row's close) |
| `shipping_corp_india_lr5d` | Log return of shipping_corp_india over 5 trading days (known at the row's close) |
| `shipping_corp_india_lr20d` | Log return of shipping_corp_india over 20 trading days (known at the row's close) |
| `adani_ports_lr5d` | Log return of adani_ports over 5 trading days (known at the row's close) |
| `adani_ports_lr20d` | Log return of adani_ports over 20 trading days (known at the row's close) |
| `nifty50_lr5d` | Log return of nifty50 over 5 trading days (known at the row's close) |
| `nifty50_lr20d` | Log return of nifty50 over 20 trading days (known at the row's close) |
| `brent_lr5d` | Log return of brent over 5 trading days (known at the row's close) |
| `brent_lr20d` | Log return of brent over 20 trading days (known at the row's close) |
| `heating_oil_lr5d` | Log return of heating_oil over 5 trading days (known at the row's close) |
| `heating_oil_lr20d` | Log return of heating_oil over 20 trading days (known at the row's close) |
| `coal_api2_lr5d` | Log return of coal_api2 over 5 trading days (known at the row's close) |
| `coal_api2_lr20d` | Log return of coal_api2 over 20 trading days (known at the row's close) |
| `iron_ore_62_lr5d` | Log return of iron_ore_62 over 5 trading days (known at the row's close) |
| `iron_ore_62_lr20d` | Log return of iron_ore_62 over 20 trading days (known at the row's close) |
| `wheat_lr5d` | Log return of wheat over 5 trading days (known at the row's close) |
| `wheat_lr20d` | Log return of wheat over 20 trading days (known at the row's close) |
| `corn_lr5d` | Log return of corn over 5 trading days (known at the row's close) |
| `corn_lr20d` | Log return of corn over 20 trading days (known at the row's close) |
| `soybean_lr5d` | Log return of soybean over 5 trading days (known at the row's close) |
| `soybean_lr20d` | Log return of soybean over 20 trading days (known at the row's close) |
| `usd_inr_lr5d` | Log return of usd_inr over 5 trading days (known at the row's close) |
| `usd_inr_lr20d` | Log return of usd_inr over 20 trading days (known at the row's close) |
| `aud_usd_lr5d` | Log return of aud_usd over 5 trading days (known at the row's close) |
| `aud_usd_lr20d` | Log return of aud_usd over 20 trading days (known at the row's close) |
| `usd_idr_lr5d` | Log return of usd_idr over 5 trading days (known at the row's close) |
| `usd_idr_lr20d` | Log return of usd_idr over 20 trading days (known at the row's close) |
| `usd_rub_lr5d` | Log return of usd_rub over 5 trading days (known at the row's close) |
| `usd_rub_lr20d` | Log return of usd_rub over 20 trading days (known at the row's close) |
| `dxy_lr5d` | Log return of dxy over 5 trading days (known at the row's close) |
| `dxy_lr20d` | Log return of dxy over 20 trading days (known at the row's close) |
| `bdry_lr1d` | BDRY 1-day log return |
| `bdry_lr1d_lag1` | BDRY 1-day log return, lagged 1 row |
| `bdry_lr1d_lag2` | BDRY 1-day log return, lagged 2 rows |
| `bdry_lr1d_lag5` | BDRY 1-day log return, lagged 5 rows |
| `bdry_vol20d` | Std of BDRY 1-day log returns over 20 rows (NaN for the first 20 rows) |
| `bdry_ma20_gap` | log(BDRY) minus log(20-row mean) (NaN for the first 19 rows) |
| `bdry_dd_60d` | log(BDRY) minus log(60-row maximum) (NaN for the first 59 rows) |
| `bdry_jump_gt20pct` | Metadata: BDRY moved more than 20% in one row (check roll / corporate action before using the return) |
| `bdry_unchanged_run_len` | Metadata: number of consecutive rows with an identical BDRY close (suspect stale prints when >= 3) |
| `dow` | Day of week (0 = Monday) |
| `month_sin` | sin(2*pi*month/12) |
| `month_cos` | cos(2*pi*month/12) |
| `y_bdry_lr_5d` | TARGET: log(BDRY at +5 rows / BDRY now) |
| `y_bdry_lr_20d` | TARGET: log(BDRY at +20 rows / BDRY now) |
| `y_bdry_up_5d` | TARGET: 1 if the 5-row forward BDRY return is positive |
| `split` | Convention only: train to 2021-12-31, val 2022, test from 2023-01-01; walk-forward with an embargo is recommended |

## D3b_proxy_weekly_features.csv

| column | description |
|---|---|
| `date` | Row date (index) |
| `bdry_freight_etf` | Breakwave Dry Bulk Shipping ETF close, USD (dry-bulk freight-futures proxy; NOT the BDI and NOT a route freight rate) |
| `star_bulk` | Star Bulk Carriers close, USD (US-listed dry-bulk shipping equity) |
| `genco` | Genco Shipping & Trading close, USD (US-listed dry-bulk shipping equity) |
| `diana_shipping` | Diana Shipping close, USD (US-listed dry-bulk shipping equity) |
| `great_eastern_shipping` | Great Eastern Shipping close, INR (NSE-listed) |
| `shipping_corp_india` | Shipping Corporation of India close, INR (NSE-listed) |
| `adani_ports` | Adani Ports and SEZ close, INR (NSE-listed) |
| `nifty50` | Nifty 50 index close |
| `brent` | Brent crude close, USD/bbl (exact ticker not documented in the supplied file) |
| `heating_oil` | Heating oil close, USD/gal (exact ticker not documented; common fuel-cost proxy) |
| `coal_api2` | API2 coal close, USD/t (exact ticker not documented; real observations end 2025-12-26) |
| `iron_ore_62` | Iron ore 62% Fe close, USD/t (exact ticker not documented) |
| `wheat` | Wheat futures close (values consistent with US cents per bushel; unit not documented) |
| `corn` | Corn futures close (values consistent with US cents per bushel; unit not documented) |
| `soybean` | Soybean futures close (values consistent with US cents per bushel; unit not documented) |
| `usd_inr` | INR per USD |
| `aud_usd` | USD per AUD |
| `usd_idr` | IDR per USD |
| `usd_rub` | RUB per USD |
| `dxy` | US dollar index |
| `bdry_freight_etf_lr1w` | Log return of bdry_freight_etf over 1 week(s) (known at the row's close) |
| `star_bulk_lr1w` | Log return of star_bulk over 1 week(s) (known at the row's close) |
| `genco_lr1w` | Log return of genco over 1 week(s) (known at the row's close) |
| `diana_shipping_lr1w` | Log return of diana_shipping over 1 week(s) (known at the row's close) |
| `great_eastern_shipping_lr1w` | Log return of great_eastern_shipping over 1 week(s) (known at the row's close) |
| `shipping_corp_india_lr1w` | Log return of shipping_corp_india over 1 week(s) (known at the row's close) |
| `adani_ports_lr1w` | Log return of adani_ports over 1 week(s) (known at the row's close) |
| `nifty50_lr1w` | Log return of nifty50 over 1 week(s) (known at the row's close) |
| `brent_lr1w` | Log return of brent over 1 week(s) (known at the row's close) |
| `heating_oil_lr1w` | Log return of heating_oil over 1 week(s) (known at the row's close) |
| `coal_api2_lr1w` | Log return of coal_api2 over 1 week(s) (known at the row's close) |
| `iron_ore_62_lr1w` | Log return of iron_ore_62 over 1 week(s) (known at the row's close) |
| `wheat_lr1w` | Log return of wheat over 1 week(s) (known at the row's close) |
| `corn_lr1w` | Log return of corn over 1 week(s) (known at the row's close) |
| `soybean_lr1w` | Log return of soybean over 1 week(s) (known at the row's close) |
| `usd_inr_lr1w` | Log return of usd_inr over 1 week(s) (known at the row's close) |
| `aud_usd_lr1w` | Log return of aud_usd over 1 week(s) (known at the row's close) |
| `usd_idr_lr1w` | Log return of usd_idr over 1 week(s) (known at the row's close) |
| `usd_rub_lr1w` | Log return of usd_rub over 1 week(s) (known at the row's close) |
| `dxy_lr1w` | Log return of dxy over 1 week(s) (known at the row's close) |
| `bdry_freight_etf_lr4w` | Log return of bdry_freight_etf over 4 week(s) (known at the row's close) |
| `star_bulk_lr4w` | Log return of star_bulk over 4 week(s) (known at the row's close) |
| `genco_lr4w` | Log return of genco over 4 week(s) (known at the row's close) |
| `diana_shipping_lr4w` | Log return of diana_shipping over 4 week(s) (known at the row's close) |
| `great_eastern_shipping_lr4w` | Log return of great_eastern_shipping over 4 week(s) (known at the row's close) |
| `shipping_corp_india_lr4w` | Log return of shipping_corp_india over 4 week(s) (known at the row's close) |
| `adani_ports_lr4w` | Log return of adani_ports over 4 week(s) (known at the row's close) |
| `nifty50_lr4w` | Log return of nifty50 over 4 week(s) (known at the row's close) |
| `brent_lr4w` | Log return of brent over 4 week(s) (known at the row's close) |
| `heating_oil_lr4w` | Log return of heating_oil over 4 week(s) (known at the row's close) |
| `coal_api2_lr4w` | Log return of coal_api2 over 4 week(s) (known at the row's close) |
| `iron_ore_62_lr4w` | Log return of iron_ore_62 over 4 week(s) (known at the row's close) |
| `wheat_lr4w` | Log return of wheat over 4 week(s) (known at the row's close) |
| `corn_lr4w` | Log return of corn over 4 week(s) (known at the row's close) |
| `soybean_lr4w` | Log return of soybean over 4 week(s) (known at the row's close) |
| `usd_inr_lr4w` | Log return of usd_inr over 4 week(s) (known at the row's close) |
| `aud_usd_lr4w` | Log return of aud_usd over 4 week(s) (known at the row's close) |
| `usd_idr_lr4w` | Log return of usd_idr over 4 week(s) (known at the row's close) |
| `usd_rub_lr4w` | Log return of usd_rub over 4 week(s) (known at the row's close) |
| `dxy_lr4w` | Log return of dxy over 4 week(s) (known at the row's close) |
| `bdry_lr1w_lag1` | BDRY weekly log return lagged 1 week |
| `bdry_lr1w_lag2` | BDRY weekly log return lagged 2 weeks |
| `bdry_lr1w_lag4` | BDRY weekly log return lagged 4 weeks |
| `bdry_vol8w` | Std of BDRY weekly log returns over 8 weeks |
| `bdry_ma8w_gap` | log(BDRY) minus log(8-week mean) |
| `week_ending_friday` | Friday that closes the week (the row's date is the last actual trading day of that week) |
| `month_sin` | sin(2*pi*month/12) |
| `month_cos` | cos(2*pi*month/12) |
| `y_bdry_lr_1w` | TARGET: log(BDRY next week / BDRY this week) |
| `y_bdry_lr_4w` | TARGET: log(BDRY in 4 weeks / BDRY now) |
| `y_bdry_up_1w` | TARGET: 1 if next week's BDRY return is positive |
| `split` | Convention only: train to 2021-12-31, val 2022, test from 2023-01-01; walk-forward with an embargo is recommended |

## D4a_pinksheet_monthly_full.csv

`month` (YYYY-MM), `available_from` (first day of the following month = earliest safe use) and 71 series; the column name ends with the unit (usd_mt, usd_dmtu, usd_bbl, usd_mmbtu, usd_kg, idx_2010_100 ...). Source names and units: `docs/pinksheet_column_dictionary.csv`.

## D4b_commodity_focus_monthly.csv

Ten energy / iron ore series from D4a (1990-01 onward) plus: `coal_australian_basis` (spot until 2022-01, futures from 2022-02), `coal_south_african_is_estimate` (World Bank-estimated months), `iron_ore_price_basis` (annual_contract before 2006, spot_cfr_china after).

## D4c_commodity_monthly_features.csv

Row `month` = r, the latest month already published (early r+1; see `available_from`). Features per series k in {coal_aus, coal_sa, iron_ore, brent}: `k_log`, `k_lr1/3/12` (log changes), `k_lr1_lag1/2`, `k_vol6`, `k_ma12_gap`; plus `coal_aus_sa_logspread`, BDI (`bdi_log`, `bdi_lr1`, `bdi_lr3`, known at the end of r), `usd_inr_lr1`, `month_sin/cos`. Targets: `y_lr1_k` = log(P[r+1]/P[r]), `y_lr3_k` = log(P[r+3]/P[r]). Metadata: `feat_month_is_estimate_sa_coal`, `target_month_is_estimate_sa_coal`, `coal_australian_basis_feat_month`, `coal_australian_basis_target_month`, `split`.

## D5a_port_annual_long.csv / D5b_port_annual_wide.csv

Fiscal-year (April-March) cargo in million tonnes, all cargo handled. `fiscal_year_raw` keeps the source label (e.g. `2025-26(P)`), `is_provisional`, `fy_end_date`, `earliest_safe_use_date` (end of the succeeding financial year, the release rule in the supplied metadata sheet). `focus4_total_mmt` = Visakhapatnam + Paradip + Haldia Dock Complex + Kolkata Dock System only (NOT the whole east coast); `total_all_major_ports_mmt` = sum of all 13 columns. `yoy_growth_pct` is computed here, not in the source.
