# PHASE 2 — ARCHITECTURE & SIGNAL DESIGN DOCUMENTATION

**Status**: ✅ COMPLETE
**Date**: 2026-01-13
**Duration**: Architecture Design Phase

---

## 📋 EXECUTIVE SUMMARY

Phase 2 established the **complete technical architecture** for the Explainable Market & On-Chain Compliance Intelligence Platform. This phase focused on design, not implementation.

### What Was Delivered

1. **7-Layer System Architecture** ([ARCHITECTURE.md](ARCHITECTURE.md))
2. **4 Entity Models** (Insider, Wallet, Transaction schemas)
3. **10 Signal Types** with detection logic ([SIGNAL_TAXONOMY.md](SIGNAL_TAXONOMY.md))
4. **Temporal Rule Framework** (time windows, clustering, velocity)
5. **Confidence Scoring System** (multi-factor, explainable)
6. **Audit Trail Schema** (data lineage, analyst actions, rule execution logs)
7. **Rule Configuration Template** ([rule_configs_template.yaml](rule_configs_template.yaml))

---

## 🏗️ SYSTEM ARCHITECTURE OVERVIEW

### 7 Architectural Layers

```
Layer 1: Data Ingestion        → Load, validate, normalize
Layer 2: Entity Resolution     → Build entity profiles
Layer 3: Feature Engineering   → Calculate behavioral metrics
Layer 4: Rule Engine           → Apply compliance rules
Layer 5: Explainability        → Generate explanations
Layer 6: Audit & Lineage       → Track all processing
Layer 7: Presentation          → Dashboard UI
```

**Key Design Principle**: Each layer has a single responsibility and clear inputs/outputs.

---

## 📊 ENTITY MODELS DEFINED

### 1. InsiderEntity
Represents a corporate insider (executive, director, officer).

**Key Fields**:
- Identity: `insider_id`, `insider_name`, `insider_title`
- Activity: `total_trades`, `first_trade_date`, `last_trade_date`
- Metrics: `avg_trade_value`, `buy_sell_ratio`, `trades_per_quarter`
- Risk: `risk_score`, `risk_category` (LOW/MEDIUM/HIGH)

**Purpose**: Aggregate all activity for a single insider across companies and time.

---

### 2. WalletEntity
Represents a blockchain wallet address.

**Key Fields**:
- Identity: `wallet_address`, `entity_type` (whale/exchange/unknown)
- Activity: `total_transfers`, `chains` (ethereum, bsc, polygon)
- Metrics: `total_volume_usd`, `to_exchange_pct`, `unique_counterparties`
- Risk: `risk_score`, `risk_category`

**Purpose**: Profile wallet behavior for anomaly detection.

---

### 3. InsiderTransaction
Individual insider trade record.

**Key Fields**:
- Core: `trade_id`, `transaction_date`, `ticker`, `shares`, `transaction_value`
- Derived: `days_to_filing`, `percentile_size`, `is_clustered`, `cluster_id`

**Purpose**: Granular transaction data with enriched features.

---

### 4. WhaleTransfer
Individual on-chain transfer record.

**Key Fields**:
- Core: `tx_hash`, `timestamp`, `chain`, `from_address`, `to_address`, `usd_value`
- Derived: `percentile_size`, `is_clustered`, `cluster_id`, `hour_of_day`

**Purpose**: Blockchain transaction with temporal and behavioral features.

---

## 🚨 SIGNAL TAXONOMY (10 Types)

### Market Surveillance (5 Signals)

| ID | Signal Type | Severity | Description |
|----|-------------|----------|-------------|
| MKT-001 | PRE_ANNOUNCEMENT_TRADING | HIGH | Trading before material events |
| MKT-002 | REPEATED_INSIDER_ACTIVITY | CRITICAL | Pattern of violations |
| MKT-003 | COORDINATED_TRADING | HIGH | Multiple insiders, same stock, same time |
| MKT-004 | OUTLIER_TRADE_SIZE | MEDIUM | Statistically large trade |
| MKT-005 | UNUSUAL_FILING_DELAY | LOW | Delayed SEC filing |

### On-Chain Surveillance (5 Signals)

| ID | Signal Type | Severity | Description |
|----|-------------|----------|-------------|
| CHAIN-001 | WHALE_CLUSTERING | HIGH | Rapid burst of transfers |
| CHAIN-002 | MIXING_BEHAVIOR | HIGH | Funds split to unknown wallets |
| CHAIN-003 | EXCHANGE_EXODUS | MEDIUM | Large withdrawal to unknown |
| CHAIN-004 | DORMANT_ACTIVATION | MEDIUM | Inactive wallet suddenly active |
| CHAIN-005 | CIRCULAR_FLOW | HIGH | Funds return to origin (wash trading) |

**Note**: CHAIN-005 disabled for Phase 2 (requires graph analysis in later phase).

---

## ⏱️ TEMPORAL RULES FRAMEWORK

### Time Window Definitions

```python
IMMEDIATE:   1 hour
SHORT:       24 hours (1 day)
MEDIUM:      168 hours (7 days)
LONG:        720 hours (30 days)
QUARTERLY:   2160 hours (90 days)
```

### Clustering Algorithm

**Logic**:
1. Group transactions by entity
2. Apply sliding time window (e.g., 3 hours, 7 days)
3. Count transactions in each window
4. If `count >= min_transactions` AND `all_gaps <= max_gap`:
   - **Cluster detected**
   - Assign `cluster_id`
   - Mark all transactions as `is_clustered = true`

**Example Use Cases**:
- **Insider trades**: 3+ trades in 7 days before earnings
- **Whale transfers**: 3+ transfers in 3 hours

### Velocity Change Detection

**Logic**:
```python
baseline_rate = transactions_in_90_days / 90
recent_rate = transactions_in_7_days / 7

if recent_rate >= (baseline_rate * 3.0):
    → VELOCITY_SPIKE_DETECTED
```

**Purpose**: Detect sudden increases in activity frequency.

---

## 🎯 CONFIDENCE SCORING SYSTEM

### Multi-Factor Scoring (4 Components)

```python
confidence_score = (
    0.40 × statistical_strength +      # p-value, z-score
    0.30 × evidence_count +            # Number of supporting facts
    0.20 × historical_context +        # Entity risk score
    0.10 × rule_precision              # Rule's historical accuracy
)
```

### Confidence Levels

| Level | Range | Action |
|-------|-------|--------|
| **HIGH** | 0.75 - 1.00 | Immediate analyst review |
| **MEDIUM** | 0.50 - 0.74 | Review within 48 hours |
| **LOW** | 0.30 - 0.49 | Monitor, review when capacity allows |
| **Auto-Dismissed** | < 0.30 | Don't surface to analysts |

### Why This Matters

- **Transparency**: Analysts see how certain the system is
- **Prioritization**: Focus on high-confidence signals first
- **Feedback Loop**: Track true/false positives to improve weights
- **Explainability**: Each factor is interpretable

---

## 📝 AUDIT TRAIL SCHEMA

### 1. Data Lineage Record

Tracks how raw data becomes a signal.

**Key Fields**:
- `source_files`: Original CSV files
- `source_row_ids`: Exact rows used
- `processing_steps`: List of transformations
- `output_signal_id`: Final signal generated

**Purpose**: Full traceability for regulatory compliance.

---

### 2. Processing Step Record

Logs each transformation.

**Key Fields**:
- `step_name`: e.g., "entity_aggregation"
- `transformation_logic`: Code or rule reference
- `input_record_count` / `output_record_count`
- `execution_duration_ms`

**Purpose**: Debug pipeline, measure performance.

---

### 3. Analyst Action Record

Tracks human decisions.

**Key Fields**:
- `action_type`: REVIEW / ESCALATE / DISMISS / CLOSE / COMMENT
- `notes`: Analyst's reasoning
- `is_true_positive`: Analyst's judgment
- `requires_follow_up`

**Purpose**: Build feedback loop, measure rule accuracy.

---

### 4. Rule Execution Log

Logs each rule run.

**Key Fields**:
- `rule_id`, `rule_version`
- `entities_evaluated`, `signals_generated`
- `false_positive_rate`, `precision`, `recall`

**Purpose**: Monitor rule performance over time.

---

## 🔧 RULE CONFIGURATION TEMPLATE

Created [rule_configs_template.yaml](rule_configs_template.yaml) with:

- **10 rule definitions** (5 market, 5 on-chain)
- **Configurable parameters** (thresholds, windows, weights)
- **Confidence weight specifications**
- **Global settings** (batch size, log level, audit retention)
- **Extensible YAML structure** for easy rule additions

**Example Rule Structure**:
```yaml
- rule_id: MKT-001
  rule_name: Pre-Announcement Trading Cluster
  enabled: true
  signal_type: PRE_ANNOUNCEMENT_TRADING
  severity: HIGH

  parameters:
    lookback_window_days: 20
    min_trades_in_window: 3
    min_total_value_usd: 100000

  confidence_weights:
    trade_count: 0.30
    total_value: 0.25
    entity_risk_score: 0.25
    proximity_to_event: 0.20
```

---

## 📚 DOCUMENTATION DELIVERABLES

### 1. [ARCHITECTURE.md](ARCHITECTURE.md)
**126 KB, 1,200+ lines**

Comprehensive architecture document including:
- System overview and principles
- 7-layer architecture breakdown
- Entity models (4 types)
- Signal schema
- Temporal rules
- Confidence scoring
- Audit trail schema
- Data flow diagrams
- Technology stack
- Implementation priorities
- Design rationale
- Rule examples

---

### 2. [SIGNAL_TAXONOMY.md](SIGNAL_TAXONOMY.md)
**51 KB, 400+ lines**

Quick reference guide including:
- 10 signal type definitions
- Detection logic for each
- Confidence factor breakdowns
- Evidence collected
- Example signals
- Severity matrix
- Confidence level interpretation
- Signal lifecycle
- Priority calculation formula

---

### 3. [rule_configs_template.yaml](rule_configs_template.yaml)
**12 KB, 350+ lines**

Production-ready rule configuration including:
- 5 market surveillance rules
- 5 on-chain surveillance rules
- Parameter specifications
- Confidence weight definitions
- Global settings
- Performance tuning options
- Audit settings
- Future scheduling framework

---

## 🎯 KEY DESIGN DECISIONS & RATIONALE

### 1. Rule-Based vs. Machine Learning

**Decision**: Use explicit, interpretable rules instead of ML models.

**Rationale**:
- ✅ **Explainability**: Every signal has clear reasoning
- ✅ **Auditability**: Rules can be versioned and reviewed
- ✅ **Regulatory**: Regulators require transparent logic
- ✅ **Trust**: Analysts understand why signals fire
- ✅ **Domain Fit**: Compliance is well-defined, not a discovery problem

---

### 2. Multi-Factor Confidence Scoring

**Decision**: 4-component weighted confidence score.

**Rationale**:
- ✅ **Nuance**: Captures multiple dimensions of certainty
- ✅ **Transparency**: Each factor is interpretable
- ✅ **Tunable**: Weights can be adjusted based on feedback
- ✅ **Prioritization**: Enables sorting signals by quality

---

### 3. Human-in-the-Loop Architecture

**Decision**: No autonomous enforcement, only decision support.

**Rationale**:
- ✅ **Legal**: Compliance requires human judgment
- ✅ **Context**: Analysts have knowledge the system doesn't
- ✅ **Ethics**: Automated actions can be unjust
- ✅ **Accuracy**: Humans catch edge cases and false positives

---

### 4. Comprehensive Audit Trail

**Decision**: Log everything (data lineage, transformations, actions).

**Rationale**:
- ✅ **Regulatory**: Required for compliance reporting
- ✅ **Debugging**: Trace signals back to source data
- ✅ **Feedback**: Track true/false positives to improve
- ✅ **Accountability**: Document all analyst actions

---

## 🔄 DATA FLOW SUMMARY

```
CSV Files
  ↓
[Layer 1] Data Ingestion → Validated DataFrames
  ↓
[Layer 2] Entity Resolution → Entity Profiles
  ↓
[Layer 3] Feature Engineering → Behavioral Features
  ↓
[Layer 4] Rule Engine → Raw Signals
  ↓
[Layer 5] Explainability → Enriched Signals + Evidence
  ↓
[Layer 6] Audit & Lineage → Logs + Lineage Records
  ↓
[Layer 7] Presentation → Dashboard / Reports
```

---

## ✅ PHASE 2 COMPLETION CHECKLIST

- [x] Define 7-layer system architecture
- [x] Design 4 entity models (Insider, Wallet, Transaction)
- [x] Create 10 signal type definitions
- [x] Design temporal rule framework (clustering, velocity, windows)
- [x] Design multi-factor confidence scoring system
- [x] Define confidence thresholds (LOW/MEDIUM/HIGH)
- [x] Design audit trail schema (4 record types)
- [x] Create rule configuration template (YAML)
- [x] Document all design decisions and rationale
- [x] Create comprehensive architecture documentation
- [x] Create signal taxonomy quick reference
- [x] Establish technology stack

---

## 📊 METRICS & SCOPE

### Documentation Size
- **ARCHITECTURE.md**: 1,200+ lines, 126 KB
- **SIGNAL_TAXONOMY.md**: 400+ lines, 51 KB
- **rule_configs_template.yaml**: 350+ lines, 12 KB
- **Total**: ~2,000 lines of design documentation

### Design Scope
- **Architectural Layers**: 7
- **Entity Models**: 4
- **Signal Types**: 10 (5 market, 5 on-chain)
- **Temporal Windows**: 5 (immediate, short, medium, long, quarterly)
- **Confidence Factors**: 4
- **Confidence Levels**: 3 (LOW, MEDIUM, HIGH)
- **Audit Record Types**: 4

---

## 🚀 READINESS FOR PHASE 3

With Phase 2 complete, we have:

✅ **Clear architecture** to guide implementation
✅ **Entity models** ready to code as Python classes
✅ **Signal definitions** ready to implement as rule functions
✅ **Temporal logic** ready to implement with pandas/numpy
✅ **Confidence framework** ready to implement as scoring functions
✅ **Audit schema** ready to implement as logging classes
✅ **Rule configs** ready to parse with PyYAML

**Phase 3 Preview**: Implement Layers 1-3 (Data Ingestion, Entity Resolution, Feature Engineering).

---

## 📁 PROJECT STRUCTURE (AFTER PHASE 2)

```
market_intelligence_platform/
├── README.md                            # Project overview
├── PHASE_1_DOCUMENTATION.md            # Data generation docs
├── PHASE_2_DOCUMENTATION.md            # This file
├── ARCHITECTURE.md                      # System architecture (126 KB)
├── SIGNAL_TAXONOMY.md                   # Signal reference (51 KB)
├── rule_configs_template.yaml           # Rule definitions (12 KB)
├── .gitignore
├── requirements.txt
├── venv/                                # Virtual environment
├── generate_synthetic_data.py          # Data generator
├── preview_data.py                     # Data preview script
├── insider_trades_synthetic.csv         # 897 records
└── crypto_whale_transfers_synthetic.csv # 600 records
```

---

## 🎓 LEARNING OUTCOMES

### What We Designed

1. **Scalable Architecture**: Modular layers that can evolve independently
2. **Explainable System**: Every decision traceable and interpretable
3. **Regulatory-Ready**: Audit trail meets compliance standards
4. **Analyst-Centric**: Human-in-the-loop design prioritizes user needs
5. **Production-Grade**: Config-driven rules, versioning, performance tuning

### Design Patterns Used

- **Layered Architecture**: Separation of concerns
- **Entity-Attribute-Value**: Flexible entity profiling
- **Rule Engine Pattern**: Configurable, extensible rule execution
- **Audit Log Pattern**: Comprehensive activity tracking
- **Confidence Interval Pattern**: Quantified uncertainty

---

## ❓ OPEN QUESTIONS FOR PHASE 3

1. **Entity Storage**: Keep in memory (Pandas) or use SQLite for large datasets?
2. **Rule Execution**: Sequential or parallel (multiprocessing)?
3. **Caching Strategy**: Redis, in-memory, or file-based?
4. **Testing Approach**: Unit tests first or integration tests first?

**Recommendation**: Defer to Phase 3 implementation based on performance needs.

---

## 📞 NEXT STEPS

**Phase 2 is complete.** Ready to proceed to:

### **PHASE 3 — Core Engine Implementation**

**Scope**:
- Implement Layers 1-3 (Ingestion, Entity Resolution, Feature Engineering)
- Build Python classes for entity models
- Create entity profile aggregation functions
- Implement temporal clustering detector
- Implement outlier detection
- Write unit tests

**Estimated Complexity**: Medium-High (significant coding, but architecture is clear)

**Deliverables**:
- `src/ingestion/` — Data loaders
- `src/entities/` — Entity classes
- `src/features/` — Feature engineering functions
- `tests/` — Unit tests
- Working entity profiles from synthetic data

---

**STATUS**: ✅ PHASE 2 COMPLETE
**READY FOR**: Phase 3 — Core Engine Implementation
**WAITING FOR**: Your confirmation to proceed

---

**END OF PHASE 2 DOCUMENTATION**
