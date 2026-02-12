# PHASE 5 — SIGNAL LINEAGE VIEWER DOCUMENTATION

**Status**: ✅ COMPLETE
**Date**: 2026-01-22
**Duration**: Implementation Phase

---

## 📋 EXECUTIVE SUMMARY

Phase 5 implemented a **comprehensive signal lineage tracking system** for the Compliance Intelligence Platform. This phase adds complete transparency and traceability for every detected signal by showing:
- Rule metadata and trigger logic
- Evidence collected
- Source data rows that triggered the signal
- Full lineage export capability
- Audit logging for all lineage operations

### What Was Delivered

1. **Lineage Section in Signals Tab** - Added "🔗 Signal Lineage" section to each signal expander
2. **Rule Metadata Display** - Shows rule ID, name, trigger logic, and parameters
3. **Source Row Extraction** - Retrieves and displays the exact dataframe rows that triggered the signal
4. **Lineage Export** - Download complete lineage as JSON file
5. **Lineage in Case Details** - Shows lineage for all signals linked to a case
6. **Audit Logging** - Tracks LINEAGE_VIEWED and LINEAGE_EXPORTED events
7. **Helper Functions** - Three new functions for lineage operations

---

## 🔗 LINEAGE COMPONENTS

### 1. Rule Metadata

**What it shows:**
- Rule ID (e.g., `EQ-001`, `CR-002`)
- Rule Name (e.g., "High Value Outlier")
- Trigger Logic (e.g., "Transaction value >= 95th percentile")
- Description (human-readable explanation)
- Additional Parameters (thresholds, window sizes, statistical methods)

**Example:**
```
Rule ID: EQ-001
Rule Name: High Value Outlier
Trigger Logic: Transaction value >= 95th percentile of all transactions
Description: Detects trades in the top 5% by value
Statistical Method: Percentile-based threshold
Threshold: 95th percentile
```

### 2. Evidence

**What it shows:**
- Key fields that triggered the rule
- Statistical values (percentiles, z-scores)
- Thresholds and comparisons
- Transaction details

**Already existed in Phase 2-4, now integrated into lineage view.**

### 3. Source Data Rows

**What it shows:**
- The exact row(s) from the original dataframe that triggered the signal
- Key columns displayed by default
- Option to view all columns
- Formatted as interactive dataframe

**For Equity Signals:**
- trade_id
- transaction_date
- ticker
- insider_name
- insider_title
- transaction_type
- shares
- price_per_share
- transaction_value

**For Crypto Signals:**
- tx_hash
- timestamp
- from_address
- to_address
- token
- chain
- amount
- usd_value

---

## 🛠️ IMPLEMENTATION DETAILS

### Core Functions

#### `get_rule_metadata(rule_id)`

Returns comprehensive metadata for a given rule ID.

**Parameters:**
- `rule_id` (str): Rule identifier (e.g., 'EQ-001')

**Returns:**
- `dict`: Rule metadata including name, trigger logic, description, and parameters

**Example:**
```python
rule_meta = get_rule_metadata('EQ-001')
# Returns:
{
    'name': 'High Value Outlier',
    'trigger_logic': 'Transaction value >= 95th percentile of all transactions',
    'description': 'Detects trades in the top 5% by value',
    'statistical_method': 'Percentile-based threshold',
    'threshold': '95th percentile',
}
```

**Supported Rules:**
- **EQ-001**: High Value Outlier (Equities)
- **EQ-002**: Repeat Insider Activity (Equities)
- **EQ-003**: Ticker Clustering (Equities)
- **CR-001**: High USD Outlier (Crypto)
- **CR-002**: Exchange Flow (Crypto)
- **CR-003**: Dormant Wake (Crypto)

---

#### `extract_source_rows_from_signal(signal, df, domain='equities')`

Extracts the source dataframe row(s) that triggered a signal.

**Parameters:**
- `signal` (dict or Series): Signal object
- `df` (DataFrame): Original dataset (equity or crypto)
- `domain` (str): 'equities' or 'crypto'

**Returns:**
- `DataFrame`: Source rows that triggered the signal

**Logic:**

1. **For Equities:**
   - Primary: Match by `trade_id`
   - Fallback: Match by combination of `insider_name`, `ticker`, and `transaction_value`

2. **For Crypto:**
   - Primary: Match by `tx_hash`
   - Fallback: Match by combination of `from_address`, `to_address`, and `usd_value`

**Example:**
```python
source_rows = extract_source_rows_from_signal(signal, df, domain='equities')
# Returns DataFrame with matching rows
```

**Error Handling:**
- Returns empty DataFrame if source rows cannot be found
- Gracefully handles missing fields
- Never raises exceptions (returns empty DataFrame on error)

---

#### `build_lineage_export(signal, df, domain='equities')`

Builds complete lineage data structure for JSON export.

**Parameters:**
- `signal` (dict or Series): Signal object
- `df` (DataFrame): Original dataset
- `domain` (str): 'equities' or 'crypto'

**Returns:**
- `dict`: Complete lineage data ready for JSON export

**Structure:**
```python
{
    'signal_id': 'EQ-HVO-TRD-001',
    'generated_at': '2026-01-22T14:30:00',
    'rule_metadata': {
        'rule_id': 'EQ-001',
        'rule_name': 'High Value Outlier',
        'trigger_logic': 'Transaction value >= 95th percentile',
        'description': 'Detects trades in top 5% by value',
        'statistical_method': 'Percentile-based threshold',
        'threshold': '95th percentile'
    },
    'signal_details': {
        'severity': 'MEDIUM',
        'confidence': 'HIGH',
        'explanation': '...'
    },
    'evidence': {
        'transaction_value': '$5,000,000',
        '95th_percentile_threshold': '$1,200,000',
        'percentile_rank': '97.5%',
        'shares': '10,000',
        'price_per_share': '$500.00'
    },
    'source_rows': [
        {
            'trade_id': 'TRD-001',
            'transaction_date': '2026-01-15',
            'ticker': 'AAPL',
            'insider_name': 'John Smith',
            'insider_title': 'CEO',
            'transaction_type': 'SELL',
            'shares': 10000,
            'price_per_share': 500.0,
            'transaction_value': 5000000.0
        }
    ],
    'source_row_count': 1
}
```

---

## 🎨 USER INTERFACE

### Signals Tab - Lineage Section

**Location:** Inside each signal expander, after Evidence section

**Components:**

1. **Rule Metadata Expander** (Expanded by default)
   - Rule ID and Name
   - Triggered At timestamp
   - Trigger Logic description
   - Rule Description
   - Additional Parameters (if any)

2. **Source Data Rows Expander** (Collapsed by default)
   - Count of source rows
   - Interactive dataframe with key columns
   - Checkbox to "Show all columns"
   - Warning if source rows unavailable

3. **Export Lineage Section**
   - "📥 Export Lineage (JSON)" download button
   - "📋 Log Lineage View" button
   - Buttons side-by-side in two columns

**Visual Flow:**
```
Signal Expander
├── Rule Info (Rule ID, Severity, Confidence, Value)
├── Explanation
├── Evidence
├── Supporting Data
├── 🔗 Signal Lineage            ← NEW
│   ├── 📖 Rule Metadata         ← NEW
│   ├── 📊 Source Data Rows      ← NEW
│   └── Export Lineage buttons   ← NEW
├── AI Copilot button
└── Case/Review buttons
```

---

### Case Details - Linked Signals Lineage

**Location:** Inside Case Detail view, within each linked signal expander

**Components:**

1. **Signal Lineage (from snapshot)** heading
2. **Rule Metadata Expander** (Collapsed by default)
   - Same content as Signals tab
3. **Export Signal Lineage** button
   - Downloads lineage from evidence snapshot
   - Includes case_id and linked_at timestamp

**Why "from snapshot"?**
- Cases store evidence snapshots when signals are linked
- Ensures historical integrity even if original data changes
- Provides immutable audit trail

**Export Structure:**
```json
{
    "signal_id": "EQ-HVO-TRD-001",
    "linked_to_case": "CASE-00001",
    "linked_at": "2026-01-22T15:00:00",
    "rule_metadata": { ... },
    "signal_details": { ... },
    "evidence_snapshot": { ... }
}
```

---

## 🔍 AUDIT LOGGING

### New Event Types

#### 1. LINEAGE_VIEWED

**When:** User clicks "📋 Log Lineage View" button

**Purpose:** Track who viewed lineage information for compliance auditing

**Details:**
```python
{
    "signal_id": "EQ-HVO-TRD-001",
    "rule_id": "EQ-001",
    "viewer": "Analyst"
}
```

#### 2. LINEAGE_EXPORTED

**When:** User clicks "📥 Export Lineage (JSON)" button

**Purpose:** Track all lineage exports for audit trail

**Details (from Signals tab):**
```python
{
    "signal_id": "EQ-HVO-TRD-001",
    "rule_id": "EQ-001",
    "export_format": "JSON"
}
```

**Details (from Case):**
```python
{
    "signal_id": "EQ-HVO-TRD-001",
    "case_id": "CASE-00001",
    "export_format": "JSON"
}
```

---

## 🚀 USAGE WORKFLOWS

### Workflow 1: View Signal Lineage in Signals Tab

1. Analyst navigates to **🚨 Signals** tab
2. Expands a signal of interest
3. Scrolls down to **🔗 Signal Lineage** section
4. Expands **📖 Rule Metadata** to see trigger logic
5. Expands **📊 Source Data Rows** to see exact source records
6. Optionally checks "Show all columns" for complete data
7. Clicks **📋 Log Lineage View** to record the review
8. System logs LINEAGE_VIEWED event to audit log

### Workflow 2: Export Signal Lineage

1. Analyst views signal lineage (as above)
2. Clicks **📥 Export Lineage (JSON)** button
3. System automatically logs LINEAGE_EXPORTED event
4. JSON file downloads to analyst's machine
5. File contains:
   - Rule metadata
   - Signal details
   - Evidence
   - Complete source row data
6. Analyst can share file with team or attach to report

### Workflow 3: Review Case Lineage

1. Analyst navigates to **🗂️ Cases** tab
2. Views case details
3. Scrolls to **🚨 Linked Signals** section
4. Expands a linked signal
5. Scrolls to **🔗 Signal Lineage (from snapshot)**
6. Views rule metadata from snapshot
7. Clicks **📥 Export Signal Lineage** to download
8. System logs export with case_id included
9. Exported JSON includes case context

### Workflow 4: Regulatory Documentation

1. Compliance officer receives audit request
2. Identifies relevant signals from audit log
3. Exports lineage for each signal
4. Lineage JSON files provide complete documentation:
   - What rule was triggered
   - What logic was applied
   - What data triggered it
   - When it was detected
5. Submits lineage exports as supporting evidence
6. Audit log shows all lineage views/exports for transparency

---

## 🔐 DESIGN DECISIONS

### Why Show Source Rows?

**Decision:** Extract and display exact dataframe rows that triggered signals.

**Rationale:**
- ✅ **Full Transparency**: Analysts see exactly what data caused the alert
- ✅ **Debugging**: Helps identify false positives or data quality issues
- ✅ **Regulatory Compliance**: Complete audit trail from raw data to signal
- ✅ **Trust**: System is not a "black box" - everything is traceable

**Alternative Considered:**
- Only show `supporting_data` (single row dict)
- **Rejected**: Doesn't handle multi-row signals (e.g., clustering rules)

---

### Why JSON Export Format?

**Decision:** Export lineage as JSON files.

**Rationale:**
- ✅ **Machine-Readable**: Can be programmatically parsed
- ✅ **Human-Readable**: Easy to inspect in text editor
- ✅ **Structured**: Maintains data hierarchy and types
- ✅ **Universal**: Works across all platforms and tools
- ✅ **Lightweight**: Small file size, easy to share

**Alternative Considered:**
- PDF export with formatted report
- **Rejected for now**: Requires additional dependencies (reportlab), more complex

**Future Enhancement:** Add PDF export in Phase 6 (Reporting)

---

### Why Separate Functions?

**Decision:** Create three separate helper functions instead of one monolithic function.

**Rationale:**
- ✅ **Single Responsibility**: Each function has one clear purpose
- ✅ **Reusability**: Functions can be used independently
- ✅ **Testability**: Easier to write unit tests
- ✅ **Maintainability**: Changes to one function don't affect others

**Functions:**
1. `get_rule_metadata()` - Rule information lookup
2. `extract_source_rows_from_signal()` - Data retrieval
3. `build_lineage_export()` - Export data construction

---

### Why Audit Lineage Operations?

**Decision:** Log all lineage views and exports to audit trail.

**Rationale:**
- ✅ **Accountability**: Know who accessed sensitive lineage data
- ✅ **Compliance**: Regulators may require access logs
- ✅ **Usage Tracking**: Understand which signals are most investigated
- ✅ **Security**: Detect unusual access patterns

**Example Use Case:**
- Regulator asks: "Who has seen the lineage for signal EQ-HVO-TRD-001?"
- Audit log shows all LINEAGE_VIEWED and LINEAGE_EXPORTED events
- Complete answer with timestamps and analyst names

---

## 📊 RULE METADATA CATALOG

### Equity Rules

#### EQ-001: High Value Outlier
```yaml
name: High Value Outlier
trigger_logic: Transaction value >= 95th percentile of all transactions
description: Detects trades in the top 5% by value
statistical_method: Percentile-based threshold
threshold: 95th percentile
```

#### EQ-002: Repeat Insider Activity
```yaml
name: Repeat Insider Activity
trigger_logic: 3+ trades by same insider within 14-day rolling window
description: Detects concentrated trading activity by single insider
temporal_method: 14-day sliding window
minimum_trades: 3
```

#### EQ-003: Ticker Clustering
```yaml
name: Ticker Clustering
trigger_logic: 3+ different insiders trading same ticker within 7 days
description: Detects potential coordination between insiders
temporal_method: 7-day sliding window
minimum_insiders: 3
```

### Crypto Rules

#### CR-001: High USD Outlier
```yaml
name: High USD Outlier
trigger_logic: Transfer value >= 95th percentile of all transfers
description: Detects whale transfers in top 5% by USD value
statistical_method: Percentile-based threshold
threshold: 95th percentile
```

#### CR-002: Exchange Flow
```yaml
name: Exchange Flow
trigger_logic: Transfer involving exchange wallet with value >= $1M
description: Detects large exchange deposits/withdrawals
value_threshold: $1,000,000
entity_type: Exchange
```

#### CR-003: Dormant Wake
```yaml
name: Dormant Wake
trigger_logic: Wallet inactive 30+ days, then transfer >= $500K
description: Detects reactivation of dormant wallets
dormancy_threshold: 30 days
value_threshold: $500,000
```

---

## 🐛 KNOWN LIMITATIONS

### 1. Source Row Extraction Not Guaranteed

**Issue:** If original dataframe has been modified or filtered, source rows may not be found.

**Mitigation:** Function returns empty DataFrame gracefully with warning message.

**Future:** Consider caching original dataframe or storing source row IDs with signals.

### 2. Multi-Row Signals Show Only Primary Row

**Issue:** Some rules (e.g., Repeat Insider Activity) involve multiple transactions, but only the triggering row is in `supporting_data`.

**Current Behavior:** Shows the primary triggering row.

**Future:** Enhance signal detection to store all related row IDs.

### 3. No Visual Lineage Graph

**Issue:** Lineage is shown as text and tables, not as a visual graph/diagram.

**Future:** Add visual lineage diagram in Phase 5+ (NetworkX + Matplotlib).

### 4. Export Button Doesn't Track Individual Downloads

**Issue:** Streamlit's `download_button` with `on_click` logs the export, but user may not actually download the file.

**Current Behavior:** Logs export when button is clicked.

**Acceptable:** Close enough for audit purposes (click indicates intent to export).

---

## 📁 PROJECT STRUCTURE (AFTER PHASE 5)

```
market_intelligence_platform/
├── README.md
├── PHASE_1_DOCUMENTATION.md            # Data generation
├── PHASE_2_DOCUMENTATION.md            # Architecture + AI Copilot
├── PHASE_4_DOCUMENTATION.md            # Case Management
├── PHASE_5_DOCUMENTATION.md            # This file
├── ARCHITECTURE.md                      # System architecture
├── SIGNAL_TAXONOMY.md                   # Signal reference
├── rule_configs_template.yaml           # Rule definitions
├── .gitignore
├── requirements.txt
├── venv/
├── app.py                              # Main application (~3100+ lines)
├── generate_synthetic_data.py
├── preview_data.py
├── insider_trades_synthetic.csv
├── crypto_whale_transfers_synthetic.csv
└── data/
    └── cases.json                      # Case persistence
```

---

## ✅ PHASE 5 COMPLETION CHECKLIST

- [x] Design lineage data structure
- [x] Implement `get_rule_metadata()` function
- [x] Implement `extract_source_rows_from_signal()` function
- [x] Implement `build_lineage_export()` function
- [x] Add lineage section to Signals tab
- [x] Add rule metadata expander
- [x] Add source rows expander with dataframe display
- [x] Add "Show all columns" checkbox
- [x] Add lineage export button
- [x] Add lineage view logging button
- [x] Add lineage section to Case detail view
- [x] Add lineage export for case signals
- [x] Implement LINEAGE_VIEWED audit event
- [x] Implement LINEAGE_EXPORTED audit event
- [x] Test Python syntax validation
- [x] Document all functions and workflows

---

## 💻 RUN INSTRUCTIONS

### 1. Start the Application

```bash
cd /Users/mokshagnamiryala/Desktop/market_intelligence_platform
source venv/bin/activate
streamlit run app.py
```

### 2. View Signal Lineage

**Option A: From Signals Tab**
1. Select domain (Equities or Crypto)
2. Go to **🚨 Signals** tab
3. Expand any signal
4. Scroll down to **🔗 Signal Lineage** section
5. Expand **📖 Rule Metadata** to see trigger logic
6. Expand **📊 Source Data Rows** to see source records
7. Click **📥 Export Lineage (JSON)** to download

**Option B: From Case Details**
1. Go to **🗂️ Cases** tab
2. View any case with linked signals
3. Scroll to **🚨 Linked Signals** section
4. Expand a signal
5. Scroll to **🔗 Signal Lineage (from snapshot)**
6. View rule metadata
7. Click **📥 Export Signal Lineage** to download

### 3. Check Audit Log

1. Open sidebar
2. Scroll down to **📋 Audit Log**
3. Expand to see all events
4. Look for:
   - `LINEAGE_VIEWED` - When analysts view lineage
   - `LINEAGE_EXPORTED` - When lineage is downloaded

---

## 📈 METRICS & SCOPE

### Code Metrics
- **Total Lines in app.py**: ~3100 lines (+600 from Phase 4)
- **New Functions**: 3 (get_rule_metadata, extract_source_rows_from_signal, build_lineage_export)
- **New UI Sections**: 2 (Signals lineage, Case lineage)
- **Audit Events**: 2 new event types

### Feature Scope
- **Rules Documented**: 6 (3 equity + 3 crypto)
- **Lineage Components**: 3 (metadata, evidence, source rows)
- **Export Formats**: 1 (JSON)
- **Audit Events**: 2 (LINEAGE_VIEWED, LINEAGE_EXPORTED)

---

## 🎓 LEARNING OUTCOMES

### What We Built

1. **Complete Transparency**: Every signal traceable to source data
2. **Rule Documentation**: Metadata catalog for all detection rules
3. **Data Lineage**: Full provenance from raw data to signal
4. **Export Capability**: Portable lineage records for compliance
5. **Audit Trail**: Complete logging of lineage access

### Patterns Used

- **Metadata Lookup Pattern**: Dictionary-based rule metadata retrieval
- **Data Extraction Pattern**: Fallback logic for finding source rows
- **Export Builder Pattern**: Structured data assembly for JSON export
- **Graceful Degradation**: Return empty results instead of raising errors
- **Audit Logging Pattern**: Track all sensitive data access

---

## 🚀 FUTURE ENHANCEMENTS

### Phase 6 — Advanced Lineage (Future)
- Visual lineage graphs (NetworkX + Matplotlib)
- PDF export with formatted reports
- Cross-signal lineage (show related signals)
- Full-text search in lineage data

### Phase 7 — Lineage Analytics (Future)
- Most frequently exported signals
- Lineage access patterns by analyst
- Signal-to-case conversion rates
- Lineage quality metrics

---

**STATUS**: ✅ PHASE 5 COMPLETE
**NO BREAKING CHANGES**: All existing features remain functional
**NO NEW DEPENDENCIES**: Uses only existing packages
**READY FOR**: Phase 6 — Advanced Analytics / Reporting (Optional)

---

**END OF PHASE 5 DOCUMENTATION**
