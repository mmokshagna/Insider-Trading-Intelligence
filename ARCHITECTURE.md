# SYSTEM ARCHITECTURE — Explainable Compliance Intelligence Platform

**Version**: 1.0
**Last Updated**: 2026-01-13
**Status**: Design Phase

---

## 📋 TABLE OF CONTENTS

1. [System Overview](#system-overview)
2. [Architectural Layers](#architectural-layers)
3. [Entity Models](#entity-models)
4. [Signal Taxonomy](#signal-taxonomy)
5. [Temporal Rules](#temporal-rules)
6. [Confidence Scoring](#confidence-scoring)
7. [Audit Trail Schema](#audit-trail-schema)
8. [Data Flow](#data-flow)
9. [Technology Stack](#technology-stack)

---

## 1. SYSTEM OVERVIEW

### Purpose
A **rule-based, explainable, human-in-the-loop** compliance intelligence system for:
- Market surveillance (insider trading detection)
- On-chain monitoring (whale wallet activity)

### Core Principles
1. **Explainability First**: Every signal must have clear reasoning
2. **Rule-Based Detection**: No black-box ML models
3. **Human-in-the-Loop**: Analysts make final decisions
4. **Audit Trail**: Complete lineage of all signals and decisions
5. **Confidence Transparency**: Quantified uncertainty levels

### Non-Goals
- ❌ Predictive modeling or forecasting
- ❌ Automated enforcement actions
- ❌ Real-time trading decisions
- ❌ Financial advice generation

---

## 2. ARCHITECTURAL LAYERS

### Layer 1: Data Ingestion
**Responsibility**: Load, validate, and normalize raw data

```
┌─────────────────────────────────────────┐
│         DATA INGESTION LAYER            │
├─────────────────────────────────────────┤
│ - CSV/API data loaders                  │
│ - Schema validation                     │
│ - Data type normalization               │
│ - Duplicate detection                   │
│ - Timestamp parsing                     │
└─────────────────────────────────────────┘
```

**Inputs**:
- `insider_trades_synthetic.csv`
- `crypto_whale_transfers_synthetic.csv`

**Outputs**:
- Validated DataFrames
- Ingestion metadata (row counts, date ranges, quality metrics)

---

### Layer 2: Entity Resolution
**Responsibility**: Build unified entity profiles across transactions

```
┌─────────────────────────────────────────┐
│       ENTITY RESOLUTION LAYER           │
├─────────────────────────────────────────┤
│ - Insider profile aggregation           │
│ - Wallet profile aggregation            │
│ - Historical activity tracking          │
│ - Entity risk scoring                   │
│ - Relationship mapping                  │
└─────────────────────────────────────────┘
```

**Inputs**:
- Normalized transaction data

**Outputs**:
- Entity profiles (see Entity Models below)
- Entity relationship graph

---

### Layer 3: Feature Engineering
**Responsibility**: Calculate behavioral metrics and statistical features

```
┌─────────────────────────────────────────┐
│      FEATURE ENGINEERING LAYER          │
├─────────────────────────────────────────┤
│ - Temporal aggregations                 │
│ - Statistical distributions             │
│ - Clustering metrics                    │
│ - Velocity calculations                 │
│ - Outlier scoring                       │
│ - Pattern detection                     │
└─────────────────────────────────────────┘
```

**Inputs**:
- Entity profiles
- Transaction history

**Outputs**:
- Engineered features (e.g., trades_last_30d, avg_trade_size, clustering_coefficient)

---

### Layer 4: Rule Engine
**Responsibility**: Apply compliance rules and generate signals

```
┌─────────────────────────────────────────┐
│           RULE ENGINE LAYER             │
├─────────────────────────────────────────┤
│ - Temporal clustering rules             │
│ - Outlier detection rules               │
│ - Pattern matching rules                │
│ - Threshold-based rules                 │
│ - Composite rules                       │
│ - Confidence scoring                    │
└─────────────────────────────────────────┘
```

**Inputs**:
- Engineered features
- Rule definitions (YAML/JSON configs)

**Outputs**:
- Signals with metadata (see Signal Taxonomy below)

---

### Layer 5: Explainability Engine
**Responsibility**: Generate human-readable explanations for signals

```
┌─────────────────────────────────────────┐
│       EXPLAINABILITY ENGINE             │
├─────────────────────────────────────────┤
│ - Evidence extraction                   │
│ - Natural language generation           │
│ - Supporting data compilation           │
│ - Counterfactual reasoning              │
│ - Confidence breakdown                  │
└─────────────────────────────────────────┘
```

**Inputs**:
- Raw signals
- Supporting transaction data

**Outputs**:
- Enriched signals with explanations
- Evidence packages for analysts

---

### Layer 6: Audit & Lineage
**Responsibility**: Track all processing steps and analyst actions

```
┌─────────────────────────────────────────┐
│        AUDIT & LINEAGE LAYER            │
├─────────────────────────────────────────┤
│ - Data lineage tracking                 │
│ - Rule execution logging                │
│ - Analyst action recording              │
│ - Version control (data + rules)        │
│ - Compliance reporting                  │
└─────────────────────────────────────────┘
```

**Inputs**:
- All system activities

**Outputs**:
- Audit logs
- Lineage graphs
- Compliance reports

---

### Layer 7: Presentation
**Responsibility**: Display signals and support analyst workflows

```
┌─────────────────────────────────────────┐
│         PRESENTATION LAYER              │
├─────────────────────────────────────────┤
│ - Signal dashboard                      │
│ - Entity detail views                   │
│ - Timeline visualizations               │
│ - Interactive filtering                 │
│ - Export capabilities                   │
└─────────────────────────────────────────┘
```

**Inputs**:
- Enriched signals
- Entity profiles

**Outputs**:
- Web UI (future: Streamlit/Dash)
- Export files (CSV, PDF reports)

---

## 3. ENTITY MODELS

### 3.1 Insider Entity

Represents a corporate insider (executive, director, officer).

```python
InsiderEntity {
    # Identification
    insider_id: str              # Unique identifier (hash of name)
    insider_name: str            # Full name
    insider_title: str           # CEO, CFO, Director, VP, etc.

    # Associated Activity
    companies: List[str]         # Tickers where insider has traded
    total_trades: int            # Lifetime trade count
    first_trade_date: date       # Earliest transaction
    last_trade_date: date        # Most recent transaction

    # Behavioral Metrics
    avg_trade_value: float       # Mean transaction value (USD)
    median_trade_value: float    # Median transaction value
    max_trade_value: float       # Largest single trade
    std_trade_value: float       # Standard deviation of trade sizes

    buy_sell_ratio: float        # Ratio of BUY to SELL transactions
    trades_per_quarter: float    # Average quarterly trade frequency

    # Risk Indicators
    large_trade_pct: float       # % of trades > 90th percentile
    clustered_trade_pct: float   # % of trades in temporal clusters

    # Risk Score
    risk_score: float            # Composite risk (0-100)
    risk_category: str           # LOW / MEDIUM / HIGH
}
```

---

### 3.2 Wallet Entity

Represents a blockchain wallet address.

```python
WalletEntity {
    # Identification
    wallet_address: str          # 0x... address
    wallet_id: str               # Short identifier (e.g., Whale_001)
    entity_type: str             # whale / exchange / unknown
    entity_name: str | None      # Named entity (if known)

    # Chain Activity
    chains: List[str]            # Blockchains used (ethereum, bsc, polygon)
    total_transfers: int         # Lifetime transfer count
    first_transfer_date: datetime
    last_transfer_date: datetime

    # Value Metrics
    total_volume_usd: float      # Lifetime USD value transferred
    avg_transfer_usd: float      # Mean transfer value
    median_transfer_usd: float
    max_transfer_usd: float
    std_transfer_usd: float

    # Behavioral Patterns
    tokens_used: List[str]       # Unique tokens transferred
    to_exchange_pct: float       # % of transfers to exchanges
    from_exchange_pct: float     # % of transfers from exchanges
    unique_counterparties: int   # Distinct wallets interacted with

    # Temporal Patterns
    transfers_per_day: float     # Average daily transfer rate
    clustered_transfer_pct: float # % in temporal clusters

    # Risk Score
    risk_score: float            # Composite risk (0-100)
    risk_category: str           # LOW / MEDIUM / HIGH
}
```

---

### 3.3 Transaction Entity (Insider Trade)

```python
InsiderTransaction {
    trade_id: str
    filing_date: date
    transaction_date: date
    ticker: str
    insider_name: str
    insider_title: str
    transaction_type: str        # BUY / SELL
    shares: int
    price_per_share: float
    transaction_value: float
    shares_owned_after: int
    security_type: str           # Common Stock / Stock Options

    # Derived Fields
    days_to_filing: int          # transaction_date → filing_date
    percentile_size: float       # Size relative to insider's history
    is_clustered: bool           # In temporal cluster?
    cluster_id: str | None       # If clustered, which cluster?
}
```

---

### 3.4 Transaction Entity (Whale Transfer)

```python
WhaleTransfer {
    tx_hash: str
    block_number: int
    timestamp: datetime
    chain: str
    from_address: str
    to_address: str
    token: str
    amount: float
    usd_value: float
    from_entity_type: str
    from_entity_name: str | None
    to_entity_type: str
    to_entity_name: str | None
    gas_fee_usd: float

    # Derived Fields
    percentile_size: float       # Size relative to from_address history
    is_clustered: bool
    cluster_id: str | None
    hour_of_day: int             # 0-23
    day_of_week: int             # 0-6
}
```

---

## 4. SIGNAL TAXONOMY

Signals are categorized by **domain** and **pattern type**.

### 4.1 Signal Categories

```
MARKET_SURVEILLANCE
├── PRE_ANNOUNCEMENT_TRADING    # Trading before material events
├── REPEATED_INSIDER_ACTIVITY   # Same insider, suspicious pattern
├── COORDINATED_TRADING         # Multiple insiders, same stock, same time
├── OUTLIER_TRADE_SIZE          # Unusually large trade
└── UNUSUAL_FILING_DELAY        # Delayed SEC filing

ON_CHAIN_SURVEILLANCE
├── WHALE_CLUSTERING            # Multiple large transfers in short window
├── MIXING_BEHAVIOR             # Transfers to unknown wallets (layering)
├── EXCHANGE_EXODUS             # Large withdrawals from exchange
├── DORMANT_ACTIVATION          # Previously inactive wallet active
└── CIRCULAR_FLOW               # Funds returning to source
```

---

### 4.2 Signal Schema

Every signal follows this structure:

```python
Signal {
    # Identification
    signal_id: str               # Unique UUID
    signal_type: str             # e.g., PRE_ANNOUNCEMENT_TRADING
    domain: str                  # MARKET_SURVEILLANCE / ON_CHAIN_SURVEILLANCE

    # Temporal Context
    generated_at: datetime       # When signal was generated
    detection_window_start: datetime
    detection_window_end: datetime

    # Entity References
    primary_entity_id: str       # Main actor (insider_id or wallet_address)
    related_entity_ids: List[str] # Other involved entities
    transaction_ids: List[str]   # Transactions triggering signal

    # Confidence & Severity
    confidence_score: float      # 0.0 - 1.0
    confidence_level: str        # LOW / MEDIUM / HIGH
    severity: str                # LOW / MEDIUM / HIGH / CRITICAL

    # Explanation
    title: str                   # Human-readable summary
    description: str             # Detailed explanation
    evidence: List[Evidence]     # Supporting data points
    rule_ids: List[str]          # Rules that triggered this signal

    # Statistical Context
    statistical_significance: float  # p-value or z-score
    baseline_comparison: dict    # Comparison to normal behavior

    # Analyst Workflow
    status: str                  # NEW / UNDER_REVIEW / ESCALATED / DISMISSED / CLOSED
    assigned_to: str | None      # Analyst username
    reviewed_at: datetime | None
    reviewer_notes: str | None

    # Audit
    data_lineage: dict           # Trace to source data
    rule_version: str            # Version of rule that fired
}
```

---

### 4.3 Evidence Schema

```python
Evidence {
    evidence_id: str
    evidence_type: str           # STATISTICAL / TEMPORAL / RELATIONAL / CONTEXTUAL

    # Content
    metric_name: str             # e.g., "trades_in_window"
    metric_value: float
    baseline_value: float        # Expected/normal value
    deviation: float             # How far from baseline

    # Explanation
    description: str             # Human-readable explanation
    visualization_data: dict | None  # Data for charts
}
```

---

## 5. TEMPORAL RULES

### 5.1 Time Window Definitions

```python
TimeWindows {
    IMMEDIATE: 1 hour
    SHORT: 24 hours (1 day)
    MEDIUM: 168 hours (7 days)
    LONG: 720 hours (30 days)
    QUARTERLY: 2160 hours (90 days)
}
```

---

### 5.2 Clustering Logic

**Definition**: Temporal clustering occurs when multiple transactions from the same entity occur within a defined time window.

```python
ClusteringRule {
    entity_id: str               # Which entity to analyze
    time_window: timedelta       # Window size (e.g., 3 days)
    min_transactions: int        # Minimum txns to form cluster (e.g., 3)
    max_gap: timedelta           # Max time between consecutive txns

    # Detection
    if (count_transactions_in_window >= min_transactions AND
        all_gaps <= max_gap):
        → CLUSTER_DETECTED
}
```

**Example**:
```
Insider "Sarah Chen CFO" has 5 trades in 72 hours (3 days):
- 2024-01-10 09:00 — SELL 10,000 shares
- 2024-01-10 14:30 — SELL 15,000 shares
- 2024-01-11 11:00 — SELL 8,000 shares
- 2024-01-12 16:00 — SELL 20,000 shares
- 2024-01-12 17:30 — SELL 5,000 shares

→ CLUSTER_DETECTED (5 txns in 3-day window)
```

---

### 5.3 Pre-Announcement Window

**Definition**: Time period before a material event (earnings announcement, product launch, regulatory filing).

```python
PreAnnouncementRule {
    event_date: date             # Material event date
    lookback_window: int         # Days before event (e.g., 20)

    # Detection
    detection_window = [event_date - lookback_window, event_date]

    for transaction in insider_transactions:
        if transaction.date in detection_window:
            → PRE_ANNOUNCEMENT_TRADING_DETECTED
}
```

**Note**: In our synthetic data, we simulated earnings announcements quarterly. In production, this would integrate with earnings calendars (APIs or manual input).

---

### 5.4 Velocity Change Detection

**Definition**: Sudden increase in transaction frequency compared to historical baseline.

```python
VelocityRule {
    entity_id: str
    baseline_period: timedelta   # Historical window (e.g., 90 days)
    detection_period: timedelta  # Recent window (e.g., 7 days)
    threshold_multiplier: float  # e.g., 3.0 (3x increase)

    # Calculation
    baseline_rate = transactions_in_baseline / baseline_period
    recent_rate = transactions_in_detection / detection_period

    if recent_rate >= (baseline_rate * threshold_multiplier):
        → VELOCITY_CHANGE_DETECTED
}
```

---

## 6. CONFIDENCE SCORING

### 6.1 Confidence Framework

Confidence represents **how certain we are** that a signal indicates genuine suspicious activity, not noise.

```python
ConfidenceScore {
    # Raw Score (0.0 - 1.0)
    raw_score: float

    # Categorical Level
    level: str  # LOW / MEDIUM / HIGH

    # Components (weighted)
    statistical_strength: float  # 0.0 - 1.0
    evidence_count: float        # 0.0 - 1.0
    historical_context: float    # 0.0 - 1.0
    rule_precision: float        # 0.0 - 1.0
}
```

---

### 6.2 Confidence Calculation

```python
def calculate_confidence(signal: Signal) -> ConfidenceScore:
    """
    Multi-factor confidence scoring.
    """

    # Factor 1: Statistical Strength (40% weight)
    # Based on z-score or p-value
    if signal.statistical_significance:
        if signal.statistical_significance < 0.01:
            stat_score = 1.0      # Very significant
        elif signal.statistical_significance < 0.05:
            stat_score = 0.7      # Significant
        elif signal.statistical_significance < 0.10:
            stat_score = 0.4      # Marginally significant
        else:
            stat_score = 0.2      # Weak
    else:
        stat_score = 0.5  # No statistical test performed

    # Factor 2: Evidence Count (30% weight)
    evidence_count = len(signal.evidence)
    if evidence_count >= 5:
        evidence_score = 1.0
    elif evidence_count >= 3:
        evidence_score = 0.7
    elif evidence_count >= 1:
        evidence_score = 0.4
    else:
        evidence_score = 0.0

    # Factor 3: Historical Context (20% weight)
    # Is this actor historically risky?
    entity_risk = get_entity_risk_score(signal.primary_entity_id)
    if entity_risk >= 75:
        context_score = 1.0
    elif entity_risk >= 50:
        context_score = 0.6
    else:
        context_score = 0.3

    # Factor 4: Rule Precision (10% weight)
    # Historical false positive rate of this rule
    rule_precision = get_rule_precision(signal.rule_ids[0])

    # Weighted Average
    raw_score = (
        0.40 * stat_score +
        0.30 * evidence_score +
        0.20 * context_score +
        0.10 * rule_precision
    )

    # Categorical Level
    if raw_score >= 0.75:
        level = "HIGH"
    elif raw_score >= 0.50:
        level = "MEDIUM"
    else:
        level = "LOW"

    return ConfidenceScore(
        raw_score=raw_score,
        level=level,
        statistical_strength=stat_score,
        evidence_count=evidence_score,
        historical_context=context_score,
        rule_precision=rule_precision
    )
```

---

### 6.3 Confidence Thresholds

```python
ConfidenceThresholds {
    # Minimum confidence to surface signal
    MINIMUM_DISPLAY: 0.30        # Below this, auto-dismiss

    # Alert thresholds
    LOW: 0.30 - 0.50            # Monitor, low priority
    MEDIUM: 0.50 - 0.75         # Investigate, medium priority
    HIGH: 0.75 - 1.00           # Urgent review, high priority
}
```

---

## 7. AUDIT TRAIL SCHEMA

### 7.1 Data Lineage Record

Tracks how raw data becomes a signal.

```python
DataLineage {
    lineage_id: str
    signal_id: str               # Which signal this traces

    # Source Data
    source_files: List[str]      # e.g., ["insider_trades_synthetic.csv"]
    source_row_ids: List[int]    # Row numbers from source
    ingestion_timestamp: datetime
    data_hash: str               # SHA-256 of source data

    # Processing Steps
    processing_steps: List[ProcessingStep]

    # Final Output
    output_signal_id: str
    generated_at: datetime
}
```

---

### 7.2 Processing Step Record

```python
ProcessingStep {
    step_id: str
    step_name: str               # e.g., "entity_aggregation"
    layer: str                   # Which architectural layer

    # Inputs
    input_data_ids: List[str]
    input_record_count: int

    # Transformation
    transformation_logic: str    # Code or rule reference
    parameters: dict             # Config used

    # Outputs
    output_data_ids: List[str]
    output_record_count: int

    # Execution
    executed_at: datetime
    execution_duration_ms: float
    status: str                  # SUCCESS / FAILED / PARTIAL
    error_message: str | None
}
```

---

### 7.3 Analyst Action Record

Tracks human decisions on signals.

```python
AnalystAction {
    action_id: str
    signal_id: str
    analyst_username: str
    action_timestamp: datetime

    # Action Details
    action_type: str             # REVIEW / ESCALATE / DISMISS / CLOSE / COMMENT
    previous_status: str
    new_status: str

    # Reasoning
    notes: str                   # Analyst's explanation
    tags: List[str]              # Categorization tags

    # Decision
    is_true_positive: bool | None  # Analyst's judgment
    requires_follow_up: bool
    escalation_reason: str | None

    # Metadata
    session_id: str
    ip_address: str              # For security audit
}
```

---

### 7.4 Rule Execution Log

```python
RuleExecutionLog {
    execution_id: str
    rule_id: str
    rule_version: str
    rule_name: str

    # Execution Context
    executed_at: datetime
    execution_duration_ms: float

    # Input
    entities_evaluated: int      # How many entities checked
    transactions_evaluated: int

    # Output
    signals_generated: int
    signals_ids: List[str]

    # Performance
    false_positive_rate: float | None  # If known
    precision: float | None
    recall: float | None
}
```

---

## 8. DATA FLOW

### End-to-End Flow Diagram

```
┌───────────────────────────────────────────────────────────────┐
│                    RAW DATA SOURCES                           │
│         (insider_trades.csv, crypto_transfers.csv)            │
└────────────────────────┬──────────────────────────────────────┘
                         │
                         ▼
┌───────────────────────────────────────────────────────────────┐
│               LAYER 1: DATA INGESTION                         │
│  - Load CSV → DataFrame                                       │
│  - Validate schema                                            │
│  - Parse timestamps                                           │
│  - Detect duplicates                                          │
└────────────────────────┬──────────────────────────────────────┘
                         │
                         ▼
┌───────────────────────────────────────────────────────────────┐
│              LAYER 2: ENTITY RESOLUTION                       │
│  - Group by insider_name / wallet_address                     │
│  - Aggregate transaction history                             │
│  - Build entity profiles                                     │
└────────────────────────┬──────────────────────────────────────┘
                         │
                         ▼
┌───────────────────────────────────────────────────────────────┐
│            LAYER 3: FEATURE ENGINEERING                       │
│  - Calculate statistical features                            │
│  - Detect temporal clusters                                  │
│  - Compute percentiles                                       │
│  - Identify outliers                                         │
└────────────────────────┬──────────────────────────────────────┘
                         │
                         ▼
┌───────────────────────────────────────────────────────────────┐
│                LAYER 4: RULE ENGINE                           │
│  - Apply compliance rules                                    │
│  - Match patterns                                            │
│  - Generate raw signals                                      │
└────────────────────────┬──────────────────────────────────────┘
                         │
                         ▼
┌───────────────────────────────────────────────────────────────┐
│            LAYER 5: EXPLAINABILITY ENGINE                     │
│  - Extract evidence                                          │
│  - Generate explanations                                     │
│  - Calculate confidence scores                               │
│  - Enrich signals                                            │
└────────────────────────┬──────────────────────────────────────┘
                         │
                         ▼
┌───────────────────────────────────────────────────────────────┐
│              LAYER 6: AUDIT & LINEAGE                         │
│  - Log all processing steps                                  │
│  - Track data lineage                                        │
│  - Record rule executions                                    │
└────────────────────────┬──────────────────────────────────────┘
                         │
                         ▼
┌───────────────────────────────────────────────────────────────┐
│               LAYER 7: PRESENTATION                           │
│  - Dashboard UI                                              │
│  - Signal prioritization                                     │
│  - Analyst workflow                                          │
│  - Export reports                                            │
└───────────────────────────────────────────────────────────────┘
```

---

## 9. TECHNOLOGY STACK

### Core Processing
- **Python 3.10+**: Core language
- **Pandas**: Data manipulation and entity aggregation
- **NumPy**: Numerical computations

### Analysis & Detection
- **SciPy**: Statistical tests (z-scores, p-values)
- **Scikit-learn**: Clustering algorithms (DBSCAN for temporal clusters)

### Visualization (Future)
- **Matplotlib/Seaborn**: Static charts
- **Plotly**: Interactive visualizations
- **Streamlit**: Dashboard UI (Phase 7+)

### Storage (Future)
- **SQLite**: Local database for audit logs
- **JSON**: Rule definitions and configs

### Testing
- **Pytest**: Unit and integration tests
- **Hypothesis**: Property-based testing

---

## 10. IMPLEMENTATION PRIORITIES

### Phase 2 (Current)
✅ Architecture design (this document)
✅ Entity models defined
✅ Signal taxonomy defined
✅ Temporal rules defined
✅ Confidence logic defined
✅ Audit schema defined

### Phase 3 (Next)
- Implement data ingestion layer
- Build entity resolution engine
- Create entity profile classes

### Phase 4
- Implement feature engineering
- Build temporal clustering detector
- Implement outlier detection

### Phase 5
- Build rule engine framework
- Implement first 3 rules (pre-announcement, clustering, outliers)
- Add confidence scoring

### Phase 6
- Build explainability engine
- Generate natural language descriptions
- Create evidence packages

### Phase 7
- Implement audit logging
- Build data lineage tracker
- Create compliance reports

### Phase 8
- Build Streamlit dashboard
- Add interactive filtering
- Analyst workflow tools

---

## 11. DESIGN DECISIONS & RATIONALE

### Why Rule-Based vs. ML?

**Decision**: Use explicit rules, not black-box ML models.

**Rationale**:
1. **Explainability**: Regulators require clear reasoning
2. **Auditability**: Rules can be versioned and reviewed
3. **Transparency**: Analysts understand why signals fire
4. **Defensibility**: Can defend decisions in investigations
5. **Domain Knowledge**: Compliance is well-defined, not a discovery problem

### Why Confidence Scoring?

**Decision**: Quantify uncertainty with multi-factor confidence scores.

**Rationale**:
1. **Prioritization**: Focus analyst time on high-confidence signals
2. **Transparency**: Analysts see how certain the system is
3. **Feedback Loop**: Track which signals are true positives to improve
4. **Risk Management**: Avoid alert fatigue from low-quality signals

### Why Human-in-the-Loop?

**Decision**: No autonomous enforcement, only decision support.

**Rationale**:
1. **Legal**: Compliance actions require human judgment
2. **Context**: Analysts have knowledge the system doesn't
3. **Ethics**: Automated enforcement can be unjust
4. **Accuracy**: Humans catch edge cases and false positives

---

## 📄 APPENDIX: RULE EXAMPLES

### Rule: Pre-Announcement Trading

```yaml
rule_id: PRE_ANN_001
rule_name: Pre-Earnings Trading Cluster
version: 1.0
domain: MARKET_SURVEILLANCE
signal_type: PRE_ANNOUNCEMENT_TRADING

parameters:
  lookback_window_days: 20
  min_trades_in_window: 3
  min_total_value_usd: 100000

logic: |
  For each insider:
    For each earnings announcement:
      window = [announcement_date - 20 days, announcement_date]
      trades_in_window = count(trades where date in window)

      if trades_in_window >= 3 AND sum(trade_values) >= 100000:
        GENERATE_SIGNAL()

confidence_factors:
  - trade_count_in_window (higher = higher confidence)
  - total_value (higher = higher confidence)
  - insider_risk_score (higher = higher confidence)
```

### Rule: Whale Clustering

```yaml
rule_id: WHALE_CLUST_001
rule_name: Temporal Transfer Clustering
version: 1.0
domain: ON_CHAIN_SURVEILLANCE
signal_type: WHALE_CLUSTERING

parameters:
  time_window_hours: 3
  min_transfers: 3
  min_total_value_usd: 1000000

logic: |
  For each wallet:
    Apply sliding window of 3 hours
    For each window:
      transfers_in_window = count(transfers where timestamp in window)

      if transfers_in_window >= 3 AND sum(usd_values) >= 1M:
        GENERATE_SIGNAL()

confidence_factors:
  - transfer_count (higher = higher confidence)
  - total_value (higher = higher confidence)
  - wallet_risk_score (higher = higher confidence)
  - time_concentration (more concentrated = higher confidence)
```

---

**END OF ARCHITECTURE DOCUMENT**
