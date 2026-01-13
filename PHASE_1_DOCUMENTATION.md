# PHASE 1 — SYNTHETIC DATA GENERATION

## ✅ COMPLETED

---

## 📋 WHAT WAS GENERATED

Two synthetic datasets have been created to simulate real-world compliance scenarios:

1. **[insider_trades_synthetic.csv](insider_trades_synthetic.csv)** — 897 insider trading records
2. **[crypto_whale_transfers_synthetic.csv](crypto_whale_transfers_synthetic.csv)** — 600 whale transfer records

---

## 📊 DATASET A: INSIDER TRADES

### Schema (12 columns)

| Column | Type | Description |
|--------|------|-------------|
| `trade_id` | String | Unique trade identifier (e.g., T000001) |
| `filing_date` | Date | When the trade was filed with SEC (2-5 days after trade) |
| `transaction_date` | Date | When the trade actually occurred |
| `ticker` | String | Company ticker symbol |
| `insider_name` | String | Name of the insider (executive/director) |
| `insider_title` | String | Role (CEO, CFO, Director, VP, COO) |
| `transaction_type` | String | BUY or SELL |
| `shares` | Integer | Number of shares traded |
| `price_per_share` | Float | Price per share in USD |
| `transaction_value` | Float | Total value of trade (shares × price) |
| `shares_owned_after` | Integer | Shares owned after transaction |
| `security_type` | String | Common Stock or Stock Options |

### Simulated Compliance Patterns

#### 1️⃣ **Clustered Trading Before Earnings**
- **High-risk insiders**: 70% of trades occur 5-20 days before earnings announcements
- **Medium-risk insiders**: 40% clustered
- **Low-risk insiders**: 10% clustered (normal behavior)

**Compliance Relevance**: Trading immediately before material events (earnings) may indicate insider information abuse.

#### 2️⃣ **Repeated Actor Behavior**
- **High-risk personas**: 15-30 trades over 2 years
- **Medium-risk personas**: 8-15 trades
- **Low-risk personas**: 3-8 trades

**Compliance Relevance**: Frequent traders, especially with consistent patterns, warrant deeper investigation.

#### 3️⃣ **Outlier Trade Sizes**
- **High-risk**: 40% of trades are "large" (50K-500K shares)
- **Medium-risk**: 20% large trades
- **Low-risk**: 5% large trades

**Compliance Relevance**: Unusually large trades relative to normal activity may signal material non-public information.

#### 4️⃣ **Temporal Patterns**
- Data spans **2 years** (730 days)
- Quarterly earnings cycles simulated
- Filing delays of 2-5 days (realistic regulatory timeline)

**Compliance Relevance**: Time-based patterns reveal trading windows and potential coordination.

#### 5️⃣ **Insider Personas**

**High-Risk Group** (5 insiders):
- John Maxwell CEO
- Sarah Chen CFO
- Robert Williams Director
- Patricia Johnson VP
- Michael Brown COO

**Medium-Risk Group** (5 insiders):
- Jennifer Davis Director
- James Wilson VP
- Lisa Anderson CFO
- David Martinez Director
- Emily Taylor VP

**Low-Risk Group** (10 insiders):
- Christopher Lee Director
- Amanda White VP
- Daniel Harris Director
- Jessica Clark VP
- Matthew Lewis Director
- Ashley Walker VP
- Joshua Hall Director
- Stephanie Allen VP
- Andrew Young Director
- Michelle King VP

---

## 🐋 DATASET B: CRYPTO WHALE TRANSFERS

### Schema (14 columns)

| Column | Type | Description |
|--------|------|-------------|
| `tx_hash` | String | Blockchain transaction hash (64 hex chars) |
| `block_number` | Integer | Block number where transaction was confirmed |
| `timestamp` | Datetime | When transaction occurred |
| `chain` | String | Blockchain (ethereum, bsc, polygon) |
| `from_address` | String | Sender wallet address (0x...) |
| `to_address` | String | Recipient wallet address (0x...) |
| `token` | String | Token transferred (USDT, USDC, ETH, BTC, etc.) |
| `amount` | Float | Amount of tokens transferred |
| `usd_value` | Float | USD value of transfer |
| `from_entity_type` | String | Exchange, whale, or unknown |
| `from_entity_name` | String | Named entity (if known) |
| `to_entity_type` | String | Exchange, whale, or unknown |
| `to_entity_name` | String | Named entity (if known) |
| `gas_fee_usd` | Float | Transaction fee in USD |

### Simulated Compliance Patterns

#### 1️⃣ **Whale Risk Profiles**
- **High-risk wallets** (8): Large amounts, frequent transfers, low exchange interaction
- **Medium-risk wallets** (12): Moderate activity
- **Low-risk wallets** (20): Normal trading behavior

**Compliance Relevance**: Risk-based segmentation allows prioritized monitoring.

#### 2️⃣ **Large Transfers (Outliers)**
- **High-risk**: 50-500× base amount multiplier
- **Medium-risk**: 10-100× multiplier
- **Low-risk**: 1-50× multiplier

**Compliance Relevance**: Unusually large transfers may indicate laundering, market manipulation, or precursors to rug pulls.

#### 3️⃣ **Temporal Clustering**
- **High-risk**: 60% of transfers clustered within 3-hour windows
- **Medium-risk**: 30% clustered
- **Low-risk**: 10% clustered

**Compliance Relevance**: Rapid, coordinated movements suggest organized activity (potential wash trading, coordinated dumps).

#### 4️⃣ **Exchange Interaction Patterns**
- **High-risk**: 30% to exchanges (70% to unknown wallets — potential mixing)
- **Medium-risk**: 50% to exchanges
- **Low-risk**: 70% to exchanges (normal trading)

**Compliance Relevance**: Transfers to unknown wallets, especially in chains, may indicate obfuscation or laundering.

#### 5️⃣ **Multi-Chain Activity**
- Ethereum (primary)
- Binance Smart Chain (BSC)
- Polygon

**Compliance Relevance**: Cross-chain movements can be used to obscure fund flows.

#### 6️⃣ **Token Types**
- **Stablecoins**: USDT, USDC, DAI (high volumes)
- **Native tokens**: ETH, BTC, WETH, WBTC

**Compliance Relevance**: Large stablecoin movements may indicate off-ramping proceeds from illicit activity.

#### 7️⃣ **Known Exchanges**
- Binance Hot 1
- Coinbase Custody 1
- Kraken Hot 1
- Huobi Hot 1
- OKX Hot 1
- Bitfinex Hot 1

**Compliance Relevance**: Entity resolution enables tracking of fund flows between known and unknown actors.

---

## 🎯 WHY THESE PATTERNS MATTER FOR COMPLIANCE

### Market Manipulation Detection
- **Coordinated trading**: Multiple insiders trading same stock around same time
- **Pump and dump**: Whale wallets accumulating then dumping

### Insider Trading Detection
- **Pre-announcement trading**: Trades clustered before material events
- **Information asymmetry**: Insiders consistently profiting from non-public info

### Money Laundering Detection
- **Layering**: Transfers through multiple wallets to obscure origin
- **Smurfing**: Breaking large amounts into smaller transfers
- **Rapid movement**: Funds moving through wallets quickly

### Market Abuse Surveillance
- **Wash trading**: Circular transfers between controlled wallets
- **Spoofing**: Large orders moved around to manipulate price

### Anomaly Detection
- **Dormant account activation**: Previously inactive wallets suddenly active
- **Velocity changes**: Sudden increase in transaction frequency
- **Volume spikes**: Unusually large trades relative to history

---

## 🔍 DATA QUALITY NOTES

### Realism Features
✅ Realistic date ranges (2 years of history)
✅ Proper filing delays (insider trades)
✅ Realistic transaction fees (crypto)
✅ Authentic blockchain structure (tx hashes, block numbers)
✅ Named entity resolution (exchanges identified)
✅ Multi-asset coverage (stocks and crypto)
✅ Risk stratification (high/medium/low personas)

### Synthetic Limitations
⚠️ **Not real data** — purely generated for demonstration
⚠️ **Simplified patterns** — real markets are more complex
⚠️ **No external data** — no news, social media, or fundamental data
⚠️ **No network effects** — limited cross-actor coordination simulation

---

## 📁 FILES CREATED

```
market_intelligence_platform/
├── generate_synthetic_data.py          # Data generation script
├── requirements.txt                     # Python dependencies
├── insider_trades_synthetic.csv         # 897 insider trade records
├── crypto_whale_transfers_synthetic.csv # 600 whale transfer records
└── PHASE_1_DOCUMENTATION.md            # This file
```

---

## 🚀 NEXT PHASE PREVIEW

**Phase 2** will focus on:
- Exploratory Data Analysis (EDA)
- Statistical profiling
- Initial pattern identification
- Visualization of key distributions
- Baseline behavior establishment

---

## ✅ PHASE 1 SIGN-OFF CHECKLIST

- [x] Generated 897 insider trade records
- [x] Generated 600 whale transfer records
- [x] Simulated high/medium/low risk personas
- [x] Implemented temporal clustering
- [x] Implemented outlier generation
- [x] Documented all patterns and compliance relevance
- [x] Created reproducible data generation script
- [x] Provided schema documentation

---

**STATUS**: ✅ PHASE 1 COMPLETE
**READY FOR**: Phase 2 — Exploratory Data Analysis
**WAITING FOR**: Your confirmation to proceed
