# PHASE 6 — RULE GOVERNANCE + VERSIONING DOCUMENTATION

**Status**: ✅ COMPLETE
**Date**: 2026-01-22
**Duration**: Implementation Phase

---

## 📋 EXECUTIVE SUMMARY

Phase 6 implemented a **comprehensive rule governance and versioning system** for the Compliance Intelligence Platform. This phase adds centralized rule management with:
- Hardcoded rule registry as single source of truth
- Enable/disable toggles for each rule
- Automatic audit logging of all rule changes
- Complete rule change history view
- Rule control affects actual signal detection execution

### What Was Delivered

1. **7th Tab: "🛡️ Rule Governance"** added to both Equities and Crypto domains
2. **Rule Registry** - Hardcoded catalog of all 6 compliance rules
3. **Rule Toggle Control** - Enable/disable rules with immediate effect
4. **Rule State Management** - Session state tracking of enabled/disabled rules
5. **Audit Logging** - RULE_TOGGLED event for every state change
6. **Change History View** - Complete timeline of all rule modifications
7. **Registry Statistics** - Summary metrics for enabled/disabled rules
8. **Signal Detection Integration** - Rules only execute if enabled

---

## 🛡️ RULE GOVERNANCE FEATURES

### Rule Registry Structure

Each rule in the registry contains:

```python
{
    'rule_id': 'EQ-001',                    # Unique identifier
    'rule_name': 'High Value Outlier',      # Human-readable name
    'description': '...',                    # Full description
    'domain': 'Equities',                    # Equities or Crypto
    'version': '1.0.0',                      # Semantic versioning
    'enabled': True,                         # Current state
    'severity_default': 'MEDIUM',            # Default severity
    'confidence_default': 'HIGH',            # Default confidence
    'trigger_logic': '...',                  # Detection logic description
}
```

### Complete Rule Registry

#### Equity Rules

**EQ-001: High Value Outlier**
- **Description**: Detects insider trades in the top 5% by transaction value using 95th percentile threshold
- **Version**: 1.0.0
- **Severity**: MEDIUM
- **Confidence**: HIGH
- **Trigger Logic**: Transaction value >= 95th percentile of all transactions

**EQ-002: Repeat Insider Activity**
- **Description**: Detects when same insider executes 3+ trades within a 14-day rolling window
- **Version**: 1.0.0
- **Severity**: HIGH
- **Confidence**: MEDIUM
- **Trigger Logic**: 3+ trades by same insider within 14-day rolling window

**EQ-003: Ticker Clustering**
- **Description**: Detects when 3+ different insiders trade the same ticker within 7 days
- **Version**: 1.0.0
- **Severity**: HIGH
- **Confidence**: MEDIUM
- **Trigger Logic**: 3+ different insiders trading same ticker within 7 days

#### Crypto Rules

**CR-001: High USD Outlier**
- **Description**: Detects whale transfers in the top 5% by USD value using 95th percentile threshold
- **Version**: 1.0.0
- **Severity**: MEDIUM
- **Confidence**: HIGH
- **Trigger Logic**: Transfer value >= 95th percentile of all transfers

**CR-002: Exchange Flow**
- **Description**: Detects large deposits/withdrawals involving exchange wallets (>= $1M)
- **Version**: 1.0.0
- **Severity**: MEDIUM
- **Confidence**: MEDIUM
- **Trigger Logic**: Transfer involving exchange wallet with value >= $1M

**CR-003: Dormant Wake**
- **Description**: Detects dormant wallets (30+ days inactive) that suddenly make large transfers (>= $500K)
- **Version**: 1.0.0
- **Severity**: MEDIUM
- **Confidence**: MEDIUM
- **Trigger Logic**: Wallet inactive 30+ days, then transfer >= $500K

---

## 🔧 IMPLEMENTATION DETAILS

### Core Functions

#### `get_rule_registry()`

Returns the current rule registry with enabled states from session state.

**Logic:**
1. Checks if session state has `rule_states`
2. If not, initializes from hardcoded `RULE_REGISTRY`
3. Merges hardcoded registry with session state enabled values
4. Returns updated registry list

**Returns:**
```python
[
    {
        'rule_id': 'EQ-001',
        'rule_name': 'High Value Outlier',
        'enabled': True,  # From session state
        ...
    },
    ...
]
```

---

#### `is_rule_enabled(rule_id)`

Checks if a specific rule is currently enabled.

**Parameters:**
- `rule_id` (str): Rule identifier (e.g., 'EQ-001')

**Returns:**
- `bool`: True if enabled, False if disabled

**Usage:**
```python
if is_rule_enabled('EQ-001'):
    all_signals.extend(detect_high_value_outlier_equity(df))
```

**Default Behavior:**
- If rule not found in session state, returns True (enabled by default)
- Ensures backward compatibility if new rules added

---

#### `toggle_rule(rule_id, new_state)`

Toggles a rule's enabled state and logs the change to audit trail.

**Parameters:**
- `rule_id` (str): Rule identifier
- `new_state` (bool): New enabled state (True/False)

**Logic:**
1. Gets current state from session state
2. Updates session state with new state
3. Logs RULE_TOGGLED event to audit trail with:
   - rule_id
   - previous_state ("enabled" or "disabled")
   - new_state ("enabled" or "disabled")
   - action ("enabled" or "disabled")

**Audit Log Entry:**
```python
{
    'timestamp': datetime.now(),
    'event_type': 'RULE_TOGGLED',
    'details': {
        'rule_id': 'EQ-001',
        'previous_state': 'enabled',
        'new_state': 'disabled',
        'action': 'disabled'
    }
}
```

---

#### `get_rule_change_history()`

Extracts rule change history from the audit log.

**Returns:**
- `list`: Filtered audit events where event_type == 'RULE_TOGGLED'

**Usage:**
```python
change_history = get_rule_change_history()
# Returns all RULE_TOGGLED events in chronological order
```

---

### Signal Detection Integration

Both `detect_all_equity_signals()` and `detect_all_crypto_signals()` now check rule states before execution.

**Before (Phase 5):**
```python
def detect_all_equity_signals(df):
    all_signals = []
    all_signals.extend(detect_high_value_outlier_equity(df))
    all_signals.extend(detect_repeat_insider(df))
    all_signals.extend(detect_ticker_cluster(df))
    return pd.DataFrame(all_signals)
```

**After (Phase 6):**
```python
def detect_all_equity_signals(df):
    all_signals = []

    if is_rule_enabled('EQ-001'):
        all_signals.extend(detect_high_value_outlier_equity(df))

    if is_rule_enabled('EQ-002'):
        all_signals.extend(detect_repeat_insider(df))

    if is_rule_enabled('EQ-003'):
        all_signals.extend(detect_ticker_cluster(df))

    return pd.DataFrame(all_signals)
```

**Impact:**
- Disabled rules are completely skipped during signal detection
- No signals generated from disabled rules
- Instant effect when toggling rules (on next detection run)

---

## 🎨 USER INTERFACE

### Rule Governance Tab Structure

**Two View Modes:**
1. **📋 Rule Registry** - View and manage all rules
2. **📜 Change History** - View all rule modifications

### Rule Registry View

**Components:**

1. **Domain Filter**
   - Dropdown: All / Equities / Crypto
   - Filters displayed rules by domain
   - Shows count of filtered rules

2. **Rule Cards**
   - Each rule displayed in expandable card
   - Status emoji: ✅ (enabled) or 🔴 (disabled)
   - Card title: `{emoji} {rule_id}: {rule_name}`

3. **Rule Card Contents**
   - **Left Column:**
     - Rule ID
     - Rule Name
     - Domain
     - Version
   - **Right Column:**
     - Status (🟢 Enabled or 🔴 Disabled)
     - Severity Default
     - Confidence Default
   - **Description:** Info box with full description
   - **Trigger Logic:** Code block with detection logic

4. **Rule Control Section**
   - Checkbox: "Enable Rule"
   - Status message:
     - Enabled: "ℹ️ This rule will execute during signal detection."
     - Disabled: "⚠️ This rule is disabled and will not execute."
   - On toggle: Success message and page reload

5. **Registry Statistics**
   - Total Rules
   - Enabled count
   - Disabled count

**Visual Flow:**
```
🛡️ Rule Governance
├── View Selector: [📋 Rule Registry] [📜 Change History]
├── Domain Filter: [All] [Equities] [Crypto]
├── "X rule(s) in registry"
├── ─────────────────────
├── ✅ EQ-001: High Value Outlier
│   ├── Rule Metadata
│   ├── Description
│   ├── Trigger Logic
│   ├── Rule Control: [✓ Enable Rule]
│   └── Status: "This rule will execute..."
├── ✅ EQ-002: Repeat Insider Activity
│   └── ...
└── Registry Statistics
    ├── Total Rules: 6
    ├── Enabled: 6
    └── Disabled: 0
```

---

### Change History View

**Components:**

1. **History Count**
   - Shows total number of changes
   - Message if no changes yet

2. **Change Event Cards**
   - Displayed in reverse chronological order (newest first)
   - Most recent change expanded by default
   - Card title: `{emoji} {timestamp} — {rule_id} {action}`
   - Action emoji:
     - 🟢 for "enabled"
     - 🔴 for "disabled"

3. **Change Event Contents**
   - **Left Column:**
     - Rule ID
     - Timestamp
   - **Right Column:**
     - Previous State
     - New State
   - **Action:** "ENABLED" or "DISABLED"

4. **Export Button**
   - "📥 Export Change History (JSON)"
   - Downloads complete history as JSON file

**Example Change Event:**
```
🟢 2026-01-22 14:30:15 — EQ-001 enabled

Rule ID: EQ-001
Timestamp: 2026-01-22 14:30:15
Previous State: disabled
New State: enabled
Action: ENABLED
```

---

## 🔍 AUDIT LOGGING

### RULE_TOGGLED Event

**When:** Every time a rule's enabled state changes

**Structure:**
```python
{
    'timestamp': datetime(2026, 1, 22, 14, 30, 15),
    'event_type': 'RULE_TOGGLED',
    'details': {
        'rule_id': 'EQ-001',
        'previous_state': 'disabled',
        'new_state': 'enabled',
        'action': 'enabled'
    }
}
```

**Fields:**
- `timestamp`: Exact time of change
- `event_type`: Always "RULE_TOGGLED"
- `rule_id`: Which rule was changed
- `previous_state`: State before change ("enabled" or "disabled")
- `new_state`: State after change ("enabled" or "disabled")
- `action`: Simplified action ("enabled" or "disabled")

**Purpose:**
- Complete audit trail of rule governance
- Regulatory compliance documentation
- Debugging signal detection issues
- Understanding rule usage patterns

---

## 🚀 USAGE WORKFLOWS

### Workflow 1: Disable a Rule

**Scenario:** Analyst wants to temporarily disable a noisy rule.

1. Navigate to **🛡️ Rule Governance** tab
2. Select **📋 Rule Registry** view
3. Expand the rule card (e.g., "EQ-002: Repeat Insider Activity")
4. Review rule description and trigger logic
5. Uncheck **"Enable Rule"** checkbox
6. System displays: "✅ Rule EQ-002 disabled!"
7. Page reloads with updated state
8. Rule card now shows 🔴 status
9. Status message: "⚠️ This rule is disabled and will not execute."
10. Go to **🚨 Signals** tab and refresh
11. No signals from EQ-002 are generated
12. Check audit log for RULE_TOGGLED event

---

### Workflow 2: Re-enable a Rule

**Scenario:** Analyst wants to re-enable a previously disabled rule.

1. Navigate to **🛡️ Rule Governance** tab
2. Select **📋 Rule Registry** view
3. Filter by domain or view all
4. Expand disabled rule (shows 🔴 status)
5. Check **"Enable Rule"** checkbox
6. System displays: "✅ Rule EQ-002 enabled!"
7. Page reloads with updated state
8. Rule card now shows ✅ status
9. Status message: "ℹ️ This rule will execute during signal detection."
10. Go to **🚨 Signals** tab and refresh
11. Signals from EQ-002 are now generated
12. Check audit log for RULE_TOGGLED event

---

### Workflow 3: Review Rule Changes

**Scenario:** Compliance officer needs to understand rule configuration history.

1. Navigate to **🛡️ Rule Governance** tab
2. Select **📜 Change History** view
3. System displays all rule changes in reverse chronological order
4. Most recent change is expanded automatically
5. Review each change event:
   - Timestamp
   - Rule ID
   - Previous state → New state
   - Action taken
6. Click **📥 Export Change History (JSON)** to download
7. Exported JSON contains complete history for documentation
8. Share with auditor or compliance team

---

### Workflow 4: Simulate Different Rule Configurations

**Scenario:** Analyst wants to test impact of different rule combinations.

**Test 1: Only High Value Rules**
1. Go to **🛡️ Rule Governance** tab
2. Disable EQ-002 (Repeat Insider)
3. Disable EQ-003 (Ticker Clustering)
4. Disable CR-002 (Exchange Flow)
5. Disable CR-003 (Dormant Wake)
6. Keep EQ-001 and CR-001 enabled
7. Go to **🚨 Signals** tab
8. Observe only outlier signals generated

**Test 2: All Rules**
1. Return to **🛡️ Rule Governance** tab
2. Re-enable all rules
3. Go to **🚨 Signals** tab
4. Observe full signal set

**Result:** Complete control over signal detection without code changes.

---

## 🔐 DESIGN DECISIONS

### Why Hardcoded Registry?

**Decision:** Store rule registry as hardcoded constant in code rather than database or config file.

**Rationale:**
- ✅ **Simplicity**: No external dependencies or file I/O
- ✅ **Version Control**: Rules tracked in git history
- ✅ **Deployment**: No config file deployment issues
- ✅ **Single File Constraint**: Maintains single file architecture
- ✅ **Performance**: No file/DB reads on every page load

**Tradeoff:**
- ❌ Requires code deployment to add new rules
- ✅ Acceptable for current phase (6 rules, stable)

**Future:** Migrate to YAML file or database when rules become more dynamic.

---

### Why Session State for Rule States?

**Decision:** Store enabled/disabled states in Streamlit session state rather than persisting to file.

**Rationale:**
- ✅ **Simplicity**: No file I/O complexity
- ✅ **User-Specific**: Each user/session has independent rule config
- ✅ **Instant**: No read/write delays
- ✅ **No Dependencies**: Works everywhere Streamlit runs

**Tradeoff:**
- ❌ States reset when session ends (browser refresh)
- ✅ Acceptable: Change history preserved in audit log
- ✅ Production can add persistence layer later

**Future:** Add persistence to JSON/DB for production use.

---

### Why Audit Every Toggle?

**Decision:** Log every rule state change to audit trail, even "toggle back and forth".

**Rationale:**
- ✅ **Transparency**: Complete history of configuration changes
- ✅ **Debugging**: Understand why signals appeared/disappeared
- ✅ **Compliance**: Required for regulatory audits
- ✅ **Accountability**: Know who made changes (timestamp recorded)

**No "Who"?**
- User didn't require "who" field
- Timestamp sufficient for demo/prototype
- Production would add user authentication

---

### Why Not Real Versioning?

**Decision:** Use semantic version strings (e.g., "1.0.0") but don't implement version control logic.

**Rationale:**
- ✅ **Future-Ready**: Version field exists for future use
- ✅ **Documentation**: Shows rules are versioned concept
- ✅ **Simplicity**: Avoid complex version comparison logic
- ✅ **Phase Scope**: Phase 6 is "Governance", not full version control

**Future:** Implement rule versioning in Phase 8+ with:
- Multiple versions per rule_id
- Version history
- Rollback capability
- Version comparison

---

## 📊 REGISTRY STATISTICS

### Default State

**All Rules Enabled:**
- Total Rules: 6
- Enabled: 6
- Disabled: 0

**By Domain:**
- Equities: 3 rules
- Crypto: 3 rules

---

## 🐛 KNOWN LIMITATIONS

### 1. Session-Scoped Rule States

**Issue:** Rule enabled/disabled states reset when browser refreshes or session ends.

**Impact:** Users must re-configure rules after each session restart.

**Workaround:** Check **📜 Change History** to see previous configuration.

**Future:** Add persistence to JSON file or database.

---

### 2. No Rule Version History

**Issue:** Only current version (1.0.0) exists. No historical versions stored.

**Impact:** Cannot view or rollback to previous rule definitions.

**Future:** Implement rule versioning with history table.

---

### 3. No User Attribution

**Issue:** Rule changes logged with timestamp but no user/analyst name.

**Impact:** Cannot determine who made changes in multi-user environment.

**Workaround:** Single-user deployments or manual documentation.

**Future:** Add user authentication and log user_id with changes.

---

### 4. No Rule Validation

**Issue:** Cannot validate that rule code matches registry metadata.

**Impact:** Registry and detection function could drift out of sync.

**Mitigation:** Manual code review ensures consistency.

**Future:** Add automated tests to verify registry matches implementation.

---

### 5. No Bulk Toggle

**Issue:** Must toggle each rule individually.

**Impact:** Slow to disable/enable multiple rules.

**Workaround:** Use domain filter to reduce list size.

**Future:** Add "Enable All" / "Disable All" buttons.

---

## 📁 PROJECT STRUCTURE (AFTER PHASE 6)

```
market_intelligence_platform/
├── README.md
├── PHASE_1_DOCUMENTATION.md            # Data generation
├── PHASE_2_DOCUMENTATION.md            # Architecture + AI Copilot
├── PHASE_4_DOCUMENTATION.md            # Case Management
├── PHASE_5_DOCUMENTATION.md            # Signal Lineage
├── PHASE_6_DOCUMENTATION.md            # This file
├── ARCHITECTURE.md                      # System architecture
├── SIGNAL_TAXONOMY.md                   # Signal reference
├── rule_configs_template.yaml           # Rule definitions (reference)
├── .gitignore
├── requirements.txt
├── venv/
├── app.py                              # Main application (~3600+ lines)
├── generate_synthetic_data.py
├── preview_data.py
├── insider_trades_synthetic.csv
├── crypto_whale_transfers_synthetic.csv
└── data/
    └── cases.json                      # Case persistence
```

---

## ✅ PHASE 6 COMPLETION CHECKLIST

- [x] Design rule registry structure
- [x] Create hardcoded RULE_REGISTRY constant
- [x] Implement `get_rule_registry()` function
- [x] Implement `is_rule_enabled()` function
- [x] Implement `toggle_rule()` function
- [x] Implement `get_rule_change_history()` function
- [x] Add rule_states to session state initialization
- [x] Update detect_all_equity_signals() to check rule states
- [x] Update detect_all_crypto_signals() to check rule states
- [x] Add 7th tab "🛡️ Rule Governance" to Equities
- [x] Add 7th tab "🛡️ Rule Governance" to Crypto
- [x] Implement Rule Registry view with filters
- [x] Implement rule cards with toggle controls
- [x] Implement registry statistics display
- [x] Implement Change History view
- [x] Add export button for change history
- [x] Add RULE_TOGGLED audit event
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

### 2. Access Rule Governance

**For Equities:**
1. Select **Equities — Insider Intelligence** in sidebar
2. Click **🛡️ Rule Governance** tab
3. Default view: **📋 Rule Registry**

**For Crypto:**
1. Select **Crypto — Whale Intelligence** in sidebar
2. Click **🛡️ Rule Governance** tab
3. Default view: **📋 Rule Registry** (filtered to Crypto)

### 3. Manage Rules

**View Rules:**
- Filter by domain (All / Equities / Crypto)
- Expand rule cards to see full details
- View trigger logic and descriptions

**Toggle Rules:**
- Check/uncheck "Enable Rule" checkbox
- System displays confirmation message
- Page reloads automatically with new state
- Verify status indicator updates (✅ or 🔴)

**View Change History:**
- Switch to **📜 Change History** view
- Review all rule modifications
- Export history as JSON for documentation

### 4. Test Rule Effectiveness

**Before Disabling:**
1. Go to **🚨 Signals** tab
2. Note the signals generated
3. Count signals from each rule

**After Disabling:**
1. Go to **🛡️ Rule Governance** tab
2. Disable a rule (e.g., EQ-002)
3. Return to **🚨 Signals** tab
4. Refresh or reload page
5. Verify signals from disabled rule no longer appear

### 5. Check Audit Trail

1. Open sidebar
2. Scroll to **📋 Audit Log**
3. Expand audit log
4. Look for **RULE_TOGGLED** events
5. Verify timestamp and rule_id recorded

---

## 📈 METRICS & SCOPE

### Code Metrics
- **Total Lines in app.py**: ~3600 lines (+500 from Phase 5)
- **New Functions**: 4 (get_rule_registry, is_rule_enabled, toggle_rule, get_rule_change_history)
- **New Constants**: 1 (RULE_REGISTRY with 6 rules)
- **New UI Tabs**: 2 (Equities + Crypto Rule Governance)
- **Audit Events**: 1 new event type (RULE_TOGGLED)

### Feature Scope
- **Rules in Registry**: 6 (3 equity + 3 crypto)
- **Registry Fields**: 8 per rule
- **View Modes**: 2 (Registry, Change History)
- **Domain Filters**: 3 (All, Equities, Crypto)
- **Toggle States**: 2 (Enabled, Disabled)

---

## 🎓 LEARNING OUTCOMES

### What We Built

1. **Centralized Governance**: Single source of truth for all compliance rules
2. **Dynamic Configuration**: Enable/disable rules without code changes
3. **Complete Audit Trail**: Every rule change logged with timestamp
4. **Transparent Control**: Clear UI showing which rules are active
5. **Immediate Effect**: Rule changes apply instantly to signal detection

### Patterns Used

- **Registry Pattern**: Central catalog of all system rules
- **State Management Pattern**: Session state for runtime configuration
- **Audit Logging Pattern**: Track all governance actions
- **Conditional Execution Pattern**: Runtime checks before rule execution
- **Change History Pattern**: Derive history from audit events

---

## 🚀 FUTURE ENHANCEMENTS

### Phase 7 — Advanced Rule Management (Future)
- Rule versioning with history
- Rule A/B testing
- Rule performance metrics (precision, recall)
- Rule parameter tuning UI
- Rule templates for rapid deployment

### Phase 8 — Multi-User Rule Governance (Future)
- User authentication
- Role-based rule management
- Approval workflows for rule changes
- Rule change notifications
- Collaborative rule editing

---

**STATUS**: ✅ PHASE 6 COMPLETE
**NO BREAKING CHANGES**: All existing features remain functional
**NO NEW DEPENDENCIES**: Uses only existing packages
**SINGLE FILE MAINTAINED**: Still in app.py (~3600 lines)

---

**END OF PHASE 6 DOCUMENTATION**
