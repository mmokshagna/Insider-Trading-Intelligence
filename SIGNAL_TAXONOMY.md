# SIGNAL TAXONOMY — Quick Reference Guide

**Purpose**: Comprehensive catalog of all detectable compliance patterns

---

## 🔍 MARKET SURVEILLANCE SIGNALS

### 1. PRE_ANNOUNCEMENT_TRADING
**ID**: `MKT-001`
**Description**: Insider trades clustered before material corporate events

**Detection Logic**:
- Time window: 5-20 days before earnings/announcements
- Minimum trades: 3 in window
- Minimum total value: $100,000

**Confidence Factors**:
- ✅ Number of trades in window (more = higher)
- ✅ Total transaction value (higher = higher)
- ✅ Insider's historical risk score
- ✅ Proximity to announcement (closer = higher)

**Evidence Collected**:
- List of trades in detection window
- Announcement date and type
- Insider's typical trading frequency
- Statistical deviation from baseline

**Example Signal**:
```
Title: "Pre-Earnings Trading Cluster Detected"
Description: "Sarah Chen CFO executed 5 SELL transactions totaling
$2.3M in the 14 days before TECH-CORP earnings announcement."
Confidence: HIGH (0.82)
Severity: HIGH
```

---

### 2. REPEATED_INSIDER_ACTIVITY
**ID**: `MKT-002`
**Description**: Same insider with consistent suspicious trading patterns

**Detection Logic**:
- Insider has 3+ separate signal triggers in 90 days
- Patterns across multiple companies or time periods

**Confidence Factors**:
- ✅ Number of previous signals
- ✅ Consistency of pattern
- ✅ Success rate of trades (if calculable)

**Evidence Collected**:
- Historical signal list
- Pattern consistency metrics
- Cross-company activity

**Example Signal**:
```
Title: "Repeated Pattern: Insider Multiple Violations"
Description: "John Maxwell CEO triggered 4 pre-announcement trading
signals across 2 companies in past 60 days."
Confidence: HIGH (0.88)
Severity: CRITICAL
```

---

### 3. COORDINATED_TRADING
**ID**: `MKT-003`
**Description**: Multiple insiders from same company trading in same window

**Detection Logic**:
- 2+ insiders from same company
- Trading within 7-day window
- Same transaction direction (all BUY or all SELL)
- Combined value > $500,000

**Confidence Factors**:
- ✅ Number of coordinating insiders
- ✅ Temporal proximity
- ✅ Value concentration

**Evidence Collected**:
- List of involved insiders
- Timeline of transactions
- Company context

**Example Signal**:
```
Title: "Coordinated Insider Trading Detected"
Description: "3 executives at PHARMA-LABS (CEO, CFO, COO) all executed
SELL orders within 48 hours, totaling $1.8M."
Confidence: MEDIUM (0.67)
Severity: HIGH
```

---

### 4. OUTLIER_TRADE_SIZE
**ID**: `MKT-004`
**Description**: Trade significantly larger than insider's historical pattern

**Detection Logic**:
- Trade value > 95th percentile of insider's history
- OR trade value > 3 standard deviations from mean
- Minimum value: $500,000

**Confidence Factors**:
- ✅ Statistical deviation (z-score)
- ✅ Absolute value
- ✅ Insider's tenure (new insiders less suspicious)

**Evidence Collected**:
- Historical trade distribution
- Z-score calculation
- Baseline statistics

**Example Signal**:
```
Title: "Outlier Trade Size Detected"
Description: "Patricia Johnson VP sold $12.5M in shares, 8.2 standard
deviations above her average trade size of $450K."
Confidence: MEDIUM (0.71)
Severity: MEDIUM
```

---

### 5. UNUSUAL_FILING_DELAY
**ID**: `MKT-005`
**Description**: SEC filing submitted later than typical delay

**Detection Logic**:
- Filing delay > 7 days (regulatory max is typically 2 business days)
- OR delay > insider's 90th percentile historical delay

**Confidence Factors**:
- ✅ Length of delay
- ✅ Regulatory deadline breach
- ✅ Insider's historical pattern

**Evidence Collected**:
- Transaction date vs. filing date
- Regulatory requirements
- Historical delay distribution

**Example Signal**:
```
Title: "Delayed SEC Filing"
Description: "Trade executed on Jan 5 but filed on Jan 18 (13 days),
exceeding typical 2-3 day delay."
Confidence: LOW (0.45)
Severity: LOW
```

---

## 🔗 ON-CHAIN SURVEILLANCE SIGNALS

### 6. WHALE_CLUSTERING
**ID**: `CHAIN-001`
**Description**: Multiple large transfers from same wallet in short time

**Detection Logic**:
- 3+ transfers within 3-hour window
- Combined value > $1,000,000
- From same wallet address

**Confidence Factors**:
- ✅ Number of transfers in cluster
- ✅ Total value
- ✅ Time concentration (tighter = higher)
- ✅ Wallet risk score

**Evidence Collected**:
- Transfer timeline
- Statistical clustering metrics
- Wallet historical frequency

**Example Signal**:
```
Title: "Whale Transfer Clustering Detected"
Description: "Wallet 0x8c49...9c5 executed 5 transfers totaling $45M
in 2.5 hours, 12x normal daily volume."
Confidence: HIGH (0.79)
Severity: HIGH
```

---

### 7. MIXING_BEHAVIOR
**ID**: `CHAIN-002`
**Description**: Transfers to multiple unknown wallets (potential layering)

**Detection Logic**:
- Wallet sends to 5+ unknown addresses in 24 hours
- Each transfer > $50,000
- Less than 20% go to known exchanges

**Confidence Factors**:
- ✅ Number of unknown destinations
- ✅ Lack of exchange interaction
- ✅ Sequential pattern (chain-like transfers)

**Evidence Collected**:
- Destination wallet types
- Transfer graph structure
- Exchange interaction ratio

**Example Signal**:
```
Title: "Potential Mixing/Layering Pattern"
Description: "Wallet 0x82ac...5af sent $8.2M to 7 unknown wallets in
18 hours, bypassing exchanges."
Confidence: MEDIUM (0.63)
Severity: HIGH
```

---

### 8. EXCHANGE_EXODUS
**ID**: `CHAIN-003`
**Description**: Large withdrawal from exchange to unknown wallet

**Detection Logic**:
- Transfer from known exchange wallet
- Destination is unknown wallet
- Value > $5,000,000
- OR value > 95th percentile for that exchange

**Confidence Factors**:
- ✅ Transfer size
- ✅ Destination obscurity
- ✅ Timing (market context)

**Evidence Collected**:
- Exchange identification
- Destination wallet history
- Market timing context

**Example Signal**:
```
Title: "Large Exchange Withdrawal to Unknown Wallet"
Description: "$23M USDT withdrawn from Binance to previously dormant
wallet 0xf63d...421."
Confidence: MEDIUM (0.58)
Severity: MEDIUM
```

---

### 9. DORMANT_ACTIVATION
**ID**: `CHAIN-004`
**Description**: Previously inactive wallet suddenly active with large volumes

**Detection Logic**:
- Wallet dormant for 180+ days
- Sudden transfer > $1,000,000
- OR sudden burst of 3+ transfers in 24 hours

**Confidence Factors**:
- ✅ Length of dormancy
- ✅ Size of activation transfer
- ✅ Destination type (exchange vs. unknown)

**Evidence Collected**:
- Last active date
- Activation transfer details
- Historical activity profile

**Example Signal**:
```
Title: "Dormant Wallet Activation"
Description: "Wallet 0x01f1...7c inactive for 287 days suddenly
transferred $4.1M BTC to unknown address."
Confidence: HIGH (0.76)
Severity: MEDIUM
```

---

### 10. CIRCULAR_FLOW
**ID**: `CHAIN-005`
**Description**: Funds return to original wallet after multiple hops

**Detection Logic**:
- Trace transfer path from wallet A
- Detect if funds return to wallet A within 7 days
- Through 2+ intermediate wallets

**Confidence Factors**:
- ✅ Number of hops
- ✅ Time to return
- ✅ Amount preservation (close to original = higher)

**Evidence Collected**:
- Full transfer path
- Intermediate wallet types
- Value changes along path

**Example Signal**:
```
Title: "Circular Fund Flow Detected"
Description: "$2.8M moved from 0xcf96...d5 → 3 wallets → back to
0xcf96...d5 in 4 days."
Confidence: MEDIUM (0.69)
Severity: HIGH
```

---

## 📊 SIGNAL SEVERITY MATRIX

| Signal Type | Typical Severity | Escalation Conditions |
|-------------|------------------|----------------------|
| PRE_ANNOUNCEMENT_TRADING | HIGH | Critical if >$5M or CEO/CFO |
| REPEATED_INSIDER_ACTIVITY | CRITICAL | Always escalate if 3+ violations |
| COORDINATED_TRADING | HIGH | Critical if board members involved |
| OUTLIER_TRADE_SIZE | MEDIUM | High if z-score > 5 |
| UNUSUAL_FILING_DELAY | LOW | Medium if delay > 10 days |
| WHALE_CLUSTERING | HIGH | Critical if >$50M in cluster |
| MIXING_BEHAVIOR | HIGH | Critical if >10 unknown wallets |
| EXCHANGE_EXODUS | MEDIUM | High if >$25M |
| DORMANT_ACTIVATION | MEDIUM | High if dormant >1 year |
| CIRCULAR_FLOW | HIGH | Critical if >5 hops |

---

## 🎯 CONFIDENCE LEVEL INTERPRETATION

### HIGH Confidence (0.75 - 1.00)
- **Action**: Immediate analyst review required
- **Typical Characteristics**:
  - Strong statistical significance (p < 0.01)
  - 5+ pieces of corroborating evidence
  - High entity risk score
  - Clear deviation from baseline

### MEDIUM Confidence (0.50 - 0.74)
- **Action**: Prioritized review within 48 hours
- **Typical Characteristics**:
  - Moderate statistical significance (p < 0.05)
  - 3-4 pieces of evidence
  - Medium entity risk score
  - Notable but not extreme deviation

### LOW Confidence (0.30 - 0.49)
- **Action**: Monitor, review when capacity allows
- **Typical Characteristics**:
  - Weak or no statistical significance
  - 1-2 pieces of evidence
  - Low entity risk score
  - Minor deviation from baseline

### Auto-Dismissed (<0.30)
- **Action**: Do not surface to analysts
- Logged for record-keeping only

---

## 🔄 SIGNAL LIFECYCLE

```
NEW
 │
 ├──→ UNDER_REVIEW (analyst assigned)
 │     │
 │     ├──→ ESCALATED (requires senior review)
 │     │     │
 │     │     └──→ CLOSED (resolution documented)
 │     │
 │     ├──→ DISMISSED (false positive)
 │     │
 │     └──→ CLOSED (true positive, action taken)
 │
 └──→ AUTO_DISMISSED (confidence < 0.30)
```

---

## 📋 SIGNAL PRIORITY CALCULATION

```python
priority_score = (
    confidence_score * 0.40 +
    severity_weight * 0.30 +
    entity_risk_score * 0.20 +
    recency_weight * 0.10
)

Severity Weights:
- CRITICAL: 1.0
- HIGH: 0.75
- MEDIUM: 0.50
- LOW: 0.25

Recency Weights:
- Last 24 hours: 1.0
- Last 7 days: 0.75
- Last 30 days: 0.50
- Older: 0.25
```

Analysts see signals sorted by `priority_score` descending.

---

**END OF SIGNAL TAXONOMY**
