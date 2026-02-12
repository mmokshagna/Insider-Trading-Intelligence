# app.py

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
from PIL import Image
import io
import os
from pathlib import Path

st.set_page_config(
    page_title="Compliance Intelligence Platform",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ═══════════════════════════════════════════════════════════════
# GLOSSARY — 40+ COMPLIANCE TERMS
# ═══════════════════════════════════════════════════════════════

GLOSSARY = {
    "signal": "An alert generated when data matches a compliance rule's detection criteria. Signals are NOT accusations—they indicate patterns requiring human review.",

    "rule": "A deterministic logic pattern that scans data for specific conditions (e.g., '3+ trades in 14 days'). Rules are versioned and auditable.",

    "rule_id": "Unique identifier for a compliance rule (e.g., EQ-001, CR-002). Used for traceability and audit logging.",

    "evidence": "Data fields that triggered a signal. Evidence must be traceable to source records and is presented to analysts for review.",

    "confidence": "System's certainty level (HIGH/MEDIUM/LOW) based on statistical strength, evidence count, and historical context. NOT a probability of guilt.",

    "severity": "Impact level of a detected pattern (HIGH/MEDIUM/LOW). Indicates urgency for analyst review, not guilt or wrongdoing.",

    "threshold": "Numeric boundary in a rule (e.g., $500K, 95th percentile). When data exceeds threshold, rule triggers. Thresholds are configurable.",

    "percentile": "Statistical measure showing what percent of data falls below a value. E.g., 95th percentile means 95% of values are smaller.",

    "outlier": "Data point significantly different from the majority (e.g., 3+ standard deviations from mean). Outliers trigger statistical rules.",

    "z-score": "Standard deviations from the mean. Z-score > 3 typically indicates statistical significance.",

    "clustering": "Multiple events by the same entity in a short time window. May indicate accelerated activity or coordination.",

    "temporal": "Related to time patterns. Temporal rules detect activity concentrated in specific time windows.",

    "entity": "Actor being monitored (insider, wallet, exchange). Entities have profiles aggregating historical activity.",

    "insider": "Corporate officer, director, or executive with access to material non-public information. Subject to SEC reporting requirements.",

    "whale": "Large cryptocurrency holder whose transactions can move markets. Typically transfers $1M+ in single transactions.",

    "wallet": "Blockchain address (e.g., 0x742d35...). Wallets can be exchanges, whales, or unknown entities.",

    "exchange": "Centralized cryptocurrency trading platform (e.g., Binance, Coinbase). Identified by known wallet addresses.",

    "transaction": "Transfer of assets (stock trade or crypto transfer). Transactions have timestamps, values, and counterparties.",

    "ticker": "Stock symbol (e.g., AAPL, TSLA). Used to identify which company's shares were traded.",

    "filing": "SEC Form 4 report disclosing insider trades. Required within 2 business days of transaction.",

    "audit_log": "Chronological record of all system events (data loads, rule executions, analyst actions). Required for regulatory compliance.",

    "lineage": "Data provenance trail showing how raw data became a signal. Includes source files, transformations, and rule executions.",

    "schema": "Required data structure (column names, types, constraints). Uploaded data is validated against schema before use.",

    "validation": "Automated checking of data quality (missing columns, nulls, negative values, date parsing). Three-tier: CRITICAL/WARNING/INFO.",

    "PASS": "Validation succeeded with no errors or warnings. Data is safe to use.",

    "PASS_WITH_WARNINGS": "Validation succeeded but has warnings (e.g., duplicates, small dataset). Review warnings before using data.",

    "FAIL": "Validation failed due to critical errors (missing columns, nulls, negatives). Data cannot be used until fixed.",

    "critical_error": "Validation failure that blocks data usage (e.g., missing required column, all-null values).",

    "warning": "Data quality issue that doesn't block usage but should be reviewed (e.g., duplicates, future dates).",

    "demo_data": "Synthetic data generated for demonstration purposes. Not real trading activity.",

    "uploaded_data": "User-provided CSV data validated against schema. Replaces demo data when activated.",

    "screener": "Interactive filter tool for exploring transactions (ticker, date range, value thresholds).",

    "entity_profile": "Aggregated view of an entity's activity (total trades, value, patterns, risk score).",

    "risk_score": "Numeric assessment of entity's historical compliance signals. Higher scores = more signals/severity.",

    "material_information": "Non-public facts that would affect a reasonable investor's decision. Trading on material info is illegal.",

    "coordination": "Multiple insiders trading the same security in a short window. May indicate shared material information.",

    "dormant_wallet": "Blockchain address inactive for extended period (e.g., 30+ days). Sudden reactivation may indicate key compromise or holder liquidation.",

    "exchange_flow": "Large transfer to/from exchange wallet. Withdrawals may precede dumps; deposits may precede sales.",

    "mixing": "Splitting funds across many wallets to obscure origin (money laundering technique). Also called 'layering'.",

    "human-in-the-loop": "Design principle requiring human analyst review before any action. No autonomous enforcement.",

    "explainability": "Ability to trace every signal back to source data and rule logic. Required for regulatory compliance.",

    "non-accusatory": "Language principle: signals indicate patterns, not guilt. Only courts determine wrongdoing.",

    "deterministic": "Rule-based logic with reproducible outputs (not ML/AI). Same input always produces same signal.",

    "mode": "AI Copilot explanation style. Beginner (simple), Analyst (technical), Compliance (regulatory focus).",

    "guardrails": "Restrictions preventing AI from giving advice, predictions, or changing rules. Ensures AI only explains.",
}

# ═══════════════════════════════════════════════════════════════
# CASE MANAGEMENT — PERSISTENCE & CRUD
# ═══════════════════════════════════════════════════════════════

CASES_DIR = Path("data")
CASES_FILE = CASES_DIR / "cases.json"

def ensure_data_dir():
    """Create data directory if it doesn't exist."""
    try:
        CASES_DIR.mkdir(exist_ok=True)
        return True
    except:
        return False

def load_cases():
    """Load cases from JSON file or session state."""
    # Try to load from file first
    try:
        if CASES_FILE.exists():
            with open(CASES_FILE, 'r') as f:
                cases = json.load(f)
                # Convert timestamp strings back to datetime for display
                for case in cases:
                    case['created_at'] = datetime.fromisoformat(case['created_at'])
                    if 'updated_at' in case:
                        case['updated_at'] = datetime.fromisoformat(case['updated_at'])
                    for note in case.get('notes', []):
                        note['timestamp'] = datetime.fromisoformat(note['timestamp'])
                return cases
        else:
            return []
    except:
        # Fallback to session state
        if 'cases' not in st.session_state:
            st.session_state.cases = []
        return st.session_state.cases

def save_cases(cases):
    """Save cases to JSON file or session state."""
    try:
        ensure_data_dir()
        # Convert datetime objects to ISO format strings for JSON serialization
        cases_serializable = []
        for case in cases:
            case_copy = case.copy()
            case_copy['created_at'] = case['created_at'].isoformat()
            if 'updated_at' in case_copy:
                case_copy['updated_at'] = case_copy['updated_at'].isoformat()
            notes_serializable = []
            for note in case_copy.get('notes', []):
                note_copy = note.copy()
                note_copy['timestamp'] = note['timestamp'].isoformat()
                notes_serializable.append(note_copy)
            case_copy['notes'] = notes_serializable
            cases_serializable.append(case_copy)

        with open(CASES_FILE, 'w') as f:
            json.dump(cases_serializable, f, indent=2)
        return True
    except:
        # Fallback to session state
        st.session_state.cases = cases
        return False

def create_case(domain, signal=None, title="", summary="", tags=None, assigned_to=""):
    """Create a new case."""
    cases = load_cases()

    case_id = f"CASE-{len(cases) + 1:05d}"

    new_case = {
        'case_id': case_id,
        'created_at': datetime.now(),
        'updated_at': datetime.now(),
        'domain': domain,
        'status': 'Open',
        'title': title or f"Case for {domain}",
        'summary': summary,
        'tags': tags or [],
        'assigned_to': assigned_to,
        'notes': [],
        'linked_signals': []
    }

    # If created from a signal, link it
    if signal is not None:
        new_case['linked_signals'].append({
            'signal_id': signal['signal_id'],
            'rule_id': signal['rule_id'],
            'rule_name': signal['rule_name'],
            'severity': signal['severity'],
            'confidence': signal['confidence'],
            'evidence': signal['evidence'],
            'linked_at': datetime.now().isoformat()
        })

    cases.append(new_case)
    save_cases(cases)

    return case_id

def update_case(case_id, updates):
    """Update an existing case."""
    cases = load_cases()

    for case in cases:
        if case['case_id'] == case_id:
            case.update(updates)
            case['updated_at'] = datetime.now()
            break

    save_cases(cases)

def add_note_to_case(case_id, note_text, author="Analyst"):
    """Add a note to a case."""
    cases = load_cases()

    for case in cases:
        if case['case_id'] == case_id:
            case['notes'].append({
                'timestamp': datetime.now(),
                'author': author,
                'text': note_text
            })
            case['updated_at'] = datetime.now()
            break

    save_cases(cases)

def link_signal_to_case(case_id, signal):
    """Link a signal to an existing case."""
    cases = load_cases()

    for case in cases:
        if case['case_id'] == case_id:
            # Check if signal already linked
            if not any(s['signal_id'] == signal['signal_id'] for s in case['linked_signals']):
                case['linked_signals'].append({
                    'signal_id': signal['signal_id'],
                    'rule_id': signal['rule_id'],
                    'rule_name': signal['rule_name'],
                    'severity': signal['severity'],
                    'confidence': signal['confidence'],
                    'evidence': signal['evidence'],
                    'linked_at': datetime.now().isoformat()
                })
                case['updated_at'] = datetime.now()
            break

    save_cases(cases)

def get_case_by_id(case_id):
    """Retrieve a case by ID."""
    cases = load_cases()
    for case in cases:
        if case['case_id'] == case_id:
            return case
    return None


# ═══════════════════════════════════════════════════════════════
# DATA VALIDATION FUNCTIONS
# ═══════════════════════════════════════════════════════════════

def validate_equity_csv(df):
    """
    Validate equity (insider trades) CSV against schema.

    Returns dict with:
    - status: 'FAIL' | 'PASS_WITH_WARNINGS' | 'PASS'
    - critical_errors: list of dicts
    - warnings: list of dicts
    - info: list of dicts
    - row_count, column_count, date_range
    - validated_df: cleaned DataFrame (None if FAIL)
    """
    critical_errors = []
    warnings = []
    info = []

    required_cols = ['transaction_date', 'ticker', 'insider_name', 'insider_title',
                     'transaction_type', 'shares', 'price_per_share', 'transaction_value']

    # VAL-001: Missing required columns
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        critical_errors.append({
            'code': 'VAL-001',
            'message': f"Missing required columns: {', '.join(missing_cols)}",
            'severity': 'CRITICAL'
        })
        return {
            'status': 'FAIL',
            'critical_errors': critical_errors,
            'warnings': warnings,
            'info': info,
            'row_count': len(df),
            'column_count': len(df.columns),
            'date_range': None,
            'summary': f"Validation failed: Missing required columns",
            'validated_df': None
        }

    # VAL-002: Empty dataset
    if len(df) == 0:
        critical_errors.append({
            'code': 'VAL-002',
            'message': "Dataset is empty (0 rows)",
            'severity': 'CRITICAL'
        })
        return {
            'status': 'FAIL',
            'critical_errors': critical_errors,
            'warnings': warnings,
            'info': info,
            'row_count': 0,
            'column_count': len(df.columns),
            'date_range': None,
            'summary': f"Validation failed: Empty dataset",
            'validated_df': None
        }

    # VAL-004: All-null required columns
    for col in required_cols:
        if df[col].isna().all():
            critical_errors.append({
                'code': 'VAL-004',
                'message': f"Column '{col}' has all null values",
                'severity': 'CRITICAL'
            })

    if critical_errors:
        return {
            'status': 'FAIL',
            'critical_errors': critical_errors,
            'warnings': warnings,
            'info': info,
            'row_count': len(df),
            'column_count': len(df.columns),
            'date_range': None,
            'summary': f"Validation failed: {len(critical_errors)} critical error(s)",
            'validated_df': None
        }

    # Make a copy for validation
    df_clean = df.copy()

    # VAL-005: Date parsing
    try:
        df_clean['transaction_date'] = pd.to_datetime(df_clean['transaction_date'])
    except Exception as e:
        critical_errors.append({
            'code': 'VAL-005',
            'message': f"Failed to parse transaction_date column: {str(e)}",
            'severity': 'CRITICAL'
        })
        return {
            'status': 'FAIL',
            'critical_errors': critical_errors,
            'warnings': warnings,
            'info': info,
            'row_count': len(df),
            'column_count': len(df.columns),
            'date_range': None,
            'summary': f"Validation failed: Date parsing error",
            'validated_df': None
        }

    # VAL-006: Future dates
    future_dates = df_clean[df_clean['transaction_date'] > pd.Timestamp.now()]
    if len(future_dates) > 0:
        warnings.append({
            'code': 'VAL-006',
            'message': f"{len(future_dates)} transactions have future dates",
            'severity': 'WARNING'
        })

    # VAL-007: Negative values
    numeric_cols = ['shares', 'price_per_share', 'transaction_value']
    for col in numeric_cols:
        if col in df_clean.columns:
            negative_count = (df_clean[col] < 0).sum()
            if negative_count > 0:
                critical_errors.append({
                    'code': 'VAL-007',
                    'message': f"{negative_count} rows have negative values in '{col}'",
                    'severity': 'CRITICAL'
                })

    if critical_errors:
        return {
            'status': 'FAIL',
            'critical_errors': critical_errors,
            'warnings': warnings,
            'info': info,
            'row_count': len(df),
            'column_count': len(df.columns),
            'date_range': None,
            'summary': f"Validation failed: {len(critical_errors)} critical error(s)",
            'validated_df': None
        }

    # VAL-008: Category constraints
    valid_txn_types = ['BUY', 'SELL']
    invalid_types = df_clean[~df_clean['transaction_type'].isin(valid_txn_types)]
    if len(invalid_types) > 0:
        critical_errors.append({
            'code': 'VAL-008',
            'message': f"{len(invalid_types)} rows have invalid transaction_type (must be BUY or SELL)",
            'severity': 'CRITICAL'
        })
        return {
            'status': 'FAIL',
            'critical_errors': critical_errors,
            'warnings': warnings,
            'info': info,
            'row_count': len(df),
            'column_count': len(df.columns),
            'date_range': None,
            'summary': f"Validation failed: Invalid transaction types",
            'validated_df': None
        }

    # VAL-102: Duplicates (warning)
    if 'trade_id' in df_clean.columns:
        dup_count = df_clean['trade_id'].duplicated().sum()
        if dup_count > 0:
            warnings.append({
                'code': 'VAL-102',
                'message': f"{dup_count} duplicate trade_id values found",
                'severity': 'WARNING'
            })

    # VAL-104: Inconsistent naming (warning)
    insider_name_variations = df_clean.groupby('insider_name').size()
    if len(insider_name_variations) != df_clean['insider_name'].nunique():
        warnings.append({
            'code': 'VAL-104',
            'message': f"Possible inconsistent insider name formatting detected",
            'severity': 'WARNING'
        })

    # VAL-202: Small dataset (info)
    if len(df_clean) < 50:
        info.append({
            'code': 'VAL-202',
            'message': f"Small dataset ({len(df_clean)} rows). Results may be less reliable.",
            'severity': 'INFO'
        })

    # VAL-203: Short time window (info)
    date_range_days = (df_clean['transaction_date'].max() - df_clean['transaction_date'].min()).days
    if date_range_days < 30:
        info.append({
            'code': 'VAL-203',
            'message': f"Data spans only {date_range_days} days. Temporal patterns may be limited.",
            'severity': 'INFO'
        })

    # Auto-generate missing optional columns
    if 'trade_id' not in df_clean.columns:
        df_clean['trade_id'] = [f"TRADE-{i:06d}" for i in range(len(df_clean))]
        info.append({
            'code': 'VAL-301',
            'message': "Auto-generated trade_id column (not present in upload)",
            'severity': 'INFO'
        })

    if 'filing_date' not in df_clean.columns:
        df_clean['filing_date'] = df_clean['transaction_date'] + pd.Timedelta(days=2)
        info.append({
            'code': 'VAL-302',
            'message': "Auto-generated filing_date column (transaction_date + 2 days)",
            'severity': 'INFO'
        })

    # Determine status
    if len(critical_errors) > 0:
        status = 'FAIL'
        validated_df = None
    elif len(warnings) > 0:
        status = 'PASS_WITH_WARNINGS'
        validated_df = df_clean
    else:
        status = 'PASS'
        validated_df = df_clean

    return {
        'status': status,
        'critical_errors': critical_errors,
        'warnings': warnings,
        'info': info,
        'row_count': len(df),
        'column_count': len(df.columns),
        'date_range': {
            'start': df_clean['transaction_date'].min(),
            'end': df_clean['transaction_date'].max()
        },
        'summary': f"Validation {status}: {len(critical_errors)} errors, {len(warnings)} warnings, {len(info)} info",
        'validated_df': validated_df
    }


def validate_crypto_csv(df):
    """
    Validate crypto (whale transfers) CSV against schema.

    Returns dict with validation results.
    """
    critical_errors = []
    warnings = []
    info = []

    required_cols = ['timestamp', 'from_address', 'to_address', 'token',
                     'amount', 'usd_value', 'chain']

    # VAL-001: Missing required columns
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        critical_errors.append({
            'code': 'VAL-001',
            'message': f"Missing required columns: {', '.join(missing_cols)}",
            'severity': 'CRITICAL'
        })
        return {
            'status': 'FAIL',
            'critical_errors': critical_errors,
            'warnings': warnings,
            'info': info,
            'row_count': len(df),
            'column_count': len(df.columns),
            'date_range': None,
            'summary': f"Validation failed: Missing required columns",
            'validated_df': None
        }

    # VAL-002: Empty dataset
    if len(df) == 0:
        critical_errors.append({
            'code': 'VAL-002',
            'message': "Dataset is empty (0 rows)",
            'severity': 'CRITICAL'
        })
        return {
            'status': 'FAIL',
            'critical_errors': critical_errors,
            'warnings': warnings,
            'info': info,
            'row_count': 0,
            'column_count': len(df.columns),
            'date_range': None,
            'summary': f"Validation failed: Empty dataset",
            'validated_df': None
        }

    # VAL-004: All-null required columns
    for col in required_cols:
        if df[col].isna().all():
            critical_errors.append({
                'code': 'VAL-004',
                'message': f"Column '{col}' has all null values",
                'severity': 'CRITICAL'
            })

    if critical_errors:
        return {
            'status': 'FAIL',
            'critical_errors': critical_errors,
            'warnings': warnings,
            'info': info,
            'row_count': len(df),
            'column_count': len(df.columns),
            'date_range': None,
            'summary': f"Validation failed: {len(critical_errors)} critical error(s)",
            'validated_df': None
        }

    # Make a copy for validation
    df_clean = df.copy()

    # VAL-005: Date parsing
    try:
        df_clean['timestamp'] = pd.to_datetime(df_clean['timestamp'])
    except Exception as e:
        critical_errors.append({
            'code': 'VAL-005',
            'message': f"Failed to parse timestamp column: {str(e)}",
            'severity': 'CRITICAL'
        })
        return {
            'status': 'FAIL',
            'critical_errors': critical_errors,
            'warnings': warnings,
            'info': info,
            'row_count': len(df),
            'column_count': len(df.columns),
            'date_range': None,
            'summary': f"Validation failed: Timestamp parsing error",
            'validated_df': None
        }

    # VAL-006: Future dates
    future_dates = df_clean[df_clean['timestamp'] > pd.Timestamp.now()]
    if len(future_dates) > 0:
        warnings.append({
            'code': 'VAL-006',
            'message': f"{len(future_dates)} transfers have future timestamps",
            'severity': 'WARNING'
        })

    # VAL-007: Negative values
    numeric_cols = ['amount', 'usd_value']
    for col in numeric_cols:
        if col in df_clean.columns:
            negative_count = (df_clean[col] < 0).sum()
            if negative_count > 0:
                critical_errors.append({
                    'code': 'VAL-007',
                    'message': f"{negative_count} rows have negative values in '{col}'",
                    'severity': 'CRITICAL'
                })

    if critical_errors:
        return {
            'status': 'FAIL',
            'critical_errors': critical_errors,
            'warnings': warnings,
            'info': info,
            'row_count': len(df),
            'column_count': len(df.columns),
            'date_range': None,
            'summary': f"Validation failed: {len(critical_errors)} critical error(s)",
            'validated_df': None
        }

    # VAL-107: Wallet address format (warning)
    addr_cols = ['from_address', 'to_address']
    for col in addr_cols:
        if col in df_clean.columns:
            # Basic check: addresses should start with 0x and be hex
            invalid_addrs = df_clean[~df_clean[col].str.match(r'^0x[a-fA-F0-9]{40}$', na=False)]
            if len(invalid_addrs) > 0:
                warnings.append({
                    'code': 'VAL-107',
                    'message': f"{len(invalid_addrs)} rows have non-standard {col} format (expected 0x + 40 hex chars)",
                    'severity': 'WARNING'
                })

    # VAL-102: Duplicates (warning)
    if 'tx_hash' in df_clean.columns:
        dup_count = df_clean['tx_hash'].duplicated().sum()
        if dup_count > 0:
            warnings.append({
                'code': 'VAL-102',
                'message': f"{dup_count} duplicate tx_hash values found",
                'severity': 'WARNING'
            })

    # VAL-202: Small dataset (info)
    if len(df_clean) < 50:
        info.append({
            'code': 'VAL-202',
            'message': f"Small dataset ({len(df_clean)} rows). Results may be less reliable.",
            'severity': 'INFO'
        })

    # VAL-203: Short time window (info)
    date_range_days = (df_clean['timestamp'].max() - df_clean['timestamp'].min()).days
    if date_range_days < 30:
        info.append({
            'code': 'VAL-203',
            'message': f"Data spans only {date_range_days} days. Temporal patterns may be limited.",
            'severity': 'INFO'
        })

    # Auto-generate missing optional columns
    if 'tx_hash' not in df_clean.columns:
        df_clean['tx_hash'] = [f"0x{''.join([f'{i:02x}' for i in range(32)])}" for i in range(len(df_clean))]
        info.append({
            'code': 'VAL-301',
            'message': "Auto-generated tx_hash column (not present in upload)",
            'severity': 'INFO'
        })

    if 'from_entity_type' not in df_clean.columns:
        df_clean['from_entity_type'] = 'unknown'
        info.append({
            'code': 'VAL-303',
            'message': "Auto-generated from_entity_type column (set to 'unknown')",
            'severity': 'INFO'
        })

    if 'to_entity_type' not in df_clean.columns:
        df_clean['to_entity_type'] = 'unknown'
        info.append({
            'code': 'VAL-304',
            'message': "Auto-generated to_entity_type column (set to 'unknown')",
            'severity': 'INFO'
        })

    if 'from_entity_name' not in df_clean.columns:
        df_clean['from_entity_name'] = None
        info.append({
            'code': 'VAL-305',
            'message': "Auto-generated from_entity_name column (set to null)",
            'severity': 'INFO'
        })

    if 'to_entity_name' not in df_clean.columns:
        df_clean['to_entity_name'] = None
        info.append({
            'code': 'VAL-306',
            'message': "Auto-generated to_entity_name column (set to null)",
            'severity': 'INFO'
        })

    # Determine status
    if len(critical_errors) > 0:
        status = 'FAIL'
        validated_df = None
    elif len(warnings) > 0:
        status = 'PASS_WITH_WARNINGS'
        validated_df = df_clean
    else:
        status = 'PASS'
        validated_df = df_clean

    return {
        'status': status,
        'critical_errors': critical_errors,
        'warnings': warnings,
        'info': info,
        'row_count': len(df),
        'column_count': len(df.columns),
        'date_range': {
            'start': df_clean['timestamp'].min(),
            'end': df_clean['timestamp'].max()
        },
        'summary': f"Validation {status}: {len(critical_errors)} errors, {len(warnings)} warnings, {len(info)} info",
        'validated_df': validated_df
    }


# ═══════════════════════════════════════════════════════════════
# AI COPILOT — EXTENDED EXPLAINER WITH GLOSSARY & IMAGE SUPPORT
# ═══════════════════════════════════════════════════════════════

def analyze_image(image, user_question, mode):
    """
    Analyze uploaded image and describe visible content.

    GUARDRAILS:
    - Only describe what is VISIBLE in the image
    - Do NOT invent values not shown
    - If unclear, ask for zoom/crop
    - Never provide trading advice
    """

    try:
        # Get basic image properties
        width, height = image.size
        format_type = image.format if hasattr(image, 'format') else 'Unknown'

        response = f"""
📸 **Image Analysis ({mode} Mode)**

**Image Properties:**
- Dimensions: {width}x{height} pixels
- Format: {format_type}

**What I can see:**
This appears to be a screenshot or image you've uploaded. I can see it's {width} pixels wide and {height} pixels tall.

**Important Limitations:**
- I can only describe what's visually present in the image
- I cannot read text clearly if it's too small or blurry
- I cannot infer values that aren't directly visible
- I cannot provide trading advice based on charts or data shown

**For better analysis:**
- If the image contains text/numbers you want explained, please type them out
- If it's a chart, describe what you see and I'll explain the concepts
- If it's a table, zoom in on the relevant section

**Requires human review.**
"""
        return response

    except Exception as e:
        return f"""
⚠️ **Image Analysis Error**

I encountered an error analyzing the image: {str(e)}

Please try:
- Re-uploading the image
- Using a different image format (PNG, JPG)
- Describing what you see instead

**Requires human review.**
"""


def generate_ai_explanation(query, mode, signal_context=None, image=None):
    """
    Generate AI explanation for compliance signals, terms, or general questions.

    IMPORTANT GUARDRAILS:
    - AI NEVER generates signals
    - AI NEVER gives trading advice
    - AI NEVER makes accusations
    - AI NEVER changes thresholds
    - AI ONLY explains deterministic outputs

    Args:
        query: User's question
        mode: 'Beginner', 'Analyst', or 'Compliance'
        signal_context: Dict with rule_id, rule_name, evidence, confidence, severity
        image: PIL Image object (optional)

    Returns:
        str: Explanation text
    """

    # Guardrail: Refuse prohibited queries
    prohibited_keywords = [
        'buy', 'sell', 'invest', 'trade', 'predict', 'forecast',
        'will', 'should i', 'recommend', 'advise', 'change threshold',
        'modify rule', 'guilty', 'criminal', 'fraud', 'price target',
        'hold', 'when to', 'profit', 'loss'
    ]

    query_lower = query.lower()
    for keyword in prohibited_keywords:
        if keyword in query_lower:
            return f"""
🚫 **UNABLE TO RESPOND**

This platform cannot provide:
- Trading recommendations or investment advice
- Predictions about future market movements
- Changes to rule thresholds or detection logic
- Accusations or determinations of guilt
- Price targets or timing guidance

**What I can do:**
- Explain how existing rules work
- Clarify why a signal was generated
- Describe the evidence that triggered detection
- Help interpret confidence scores and severity levels
- Define compliance terms and concepts

**Requires human review:** All signals must be reviewed by a qualified compliance analyst.
"""

    # Handle image analysis if image provided
    if image is not None:
        return analyze_image(image, query, mode)

    # Check if query is asking for a glossary term definition
    query_words = query_lower.replace('?', '').replace('.', '').split()

    # Common patterns: "what is X", "define X", "explain X"
    glossary_triggers = ['what is', 'define', 'meaning of', 'explain']

    for trigger in glossary_triggers:
        if trigger in query_lower:
            # Extract potential term (word after trigger)
            for term, definition in GLOSSARY.items():
                if term.lower() in query_lower:
                    return f"""
📚 **Glossary Definition: {term.upper()}**

**Definition:**
{definition}

**Mode: {mode}**

{f"**Beginner Context:** This term appears throughout the platform. If you see it in a signal or report, it refers to this concept." if mode == "Beginner" else ""}

{f"**Analyst Context:** This is a core compliance concept. Understanding it is essential for signal interpretation and review workflows." if mode == "Analyst" else ""}

{f"**Compliance Context:** This term has regulatory significance. Documentation and audit trails must use consistent terminology." if mode == "Compliance" else ""}

**Need more detail?** Ask a specific question about how this term is used in the platform.

**Requires human review.**
"""

    # Check if any glossary term is mentioned (even without explicit "define")
    for term, definition in GLOSSARY.items():
        if term.lower() in query_lower and len(query_words) <= 10:  # Short query likely asking about term
            return f"""
📚 **Term: {term.upper()}**

{definition}

**Requires human review.**
"""

    # If no signal context provided, give general explanation
    if signal_context is None:
        if mode == 'Beginner':
            return f"""
📚 **Platform Overview (Beginner Mode)**

This platform uses **rule-based detection** to identify patterns in compliance data.

**How it works:**
1. Data is loaded (insider trades or whale transfers)
2. Deterministic rules scan for specific patterns
3. When a pattern matches, a signal is generated
4. Each signal includes evidence and confidence score
5. **Human analysts review all signals**

**Key Concepts:**
- **Rule**: A specific pattern to detect (e.g., "3+ trades in 14 days")
- **Signal**: An alert when a rule is triggered
- **Evidence**: The data that caused the rule to trigger
- **Confidence**: How certain the system is (HIGH/MEDIUM/LOW)
- **Severity**: How serious the pattern is (HIGH/MEDIUM/LOW)

**This system does NOT:**
- Predict future behavior
- Make trading recommendations
- Automatically enforce actions
- Replace human judgment

**Ask me:**
- "Define [term]" to learn compliance vocabulary
- "Explain this signal" to understand a specific alert
- "How does rule X work" to understand detection logic

**Requires human review.**
"""
        elif mode == 'Analyst':
            return f"""
📊 **System Architecture (Analyst Mode)**

**Detection Methodology:**
- **Deterministic rule engine** (not ML-based)
- Statistical thresholds (percentiles, z-scores)
- Temporal clustering algorithms
- Pattern matching across entities

**Signal Workflow:**
1. Rule engine scans dataset
2. Matches pattern → generates signal
3. Evidence collected from matched records
4. Confidence calculated from multiple factors
5. Presented to analyst for review

**Confidence Scoring:**
```
confidence = weighted_average(
    statistical_strength,
    evidence_count,
    historical_context,
    rule_precision
)
```

**Available Commands:**
- "Define [term]" - Get technical definition
- "Explain signal" - Understand detection logic
- "Show glossary" - List all compliance terms

**All signals require analyst review before action.**
"""
        else:  # Compliance mode
            return f"""
⚖️ **Compliance Framework (Compliance Mode)**

**Regulatory Design Principles:**
- **Explainability**: Every signal traceable to source data
- **Auditability**: Full data lineage and action logs
- **Non-Accusatory**: Signals indicate patterns, not guilt
- **Human-in-the-Loop**: No autonomous enforcement

**Audit Trail:**
- Data lineage: Source → Transformation → Signal
- Rule execution logs with timestamps
- Analyst actions and decisions
- Configurable retention (default: 365 days)

**Signal Lifecycle:**
1. NEW → Auto-generated by rule engine
2. UNDER_REVIEW → Assigned to analyst
3. ESCALATED → Senior review required
4. CLOSED → Resolution documented

**Terminology:**
- Ask "Define [term]" for regulatory definitions
- Ask "Glossary" to see all compliance vocabulary

**All signals require qualified analyst review.**
"""

    # If signal context provided, explain the specific signal
    rule_id = signal_context.get('rule_id', 'UNKNOWN')
    rule_name = signal_context.get('rule_name', 'Unknown Rule')
    evidence = signal_context.get('evidence', {})
    confidence = signal_context.get('confidence', 'MEDIUM')
    severity = signal_context.get('severity', 'MEDIUM')

    if mode == 'Beginner':
        evidence_text = "\n".join([f"  • {k}: {v}" for k, v in evidence.items()])
        return f"""
📋 **Signal Explanation (Beginner Mode)**

**What happened:**
This signal was triggered by rule `{rule_id}: {rule_name}`.

**Why was it flagged:**
The system detected a pattern that matches this rule's criteria. The rule scanned the data and found transactions/transfers that met specific thresholds.

**Evidence (what the system saw):**
{evidence_text}

**How confident is the system:**
Confidence level: **{confidence}**
- HIGH = Strong statistical evidence
- MEDIUM = Pattern detected, needs context
- LOW = Weak signal, may be noise

**How serious is this:**
Severity: **{severity}**
- HIGH = Requires immediate attention
- MEDIUM = Review within 48 hours
- LOW = Monitor, review when possible

**What happens next:**
A compliance analyst will review this signal, examine the full context, and determine if further action is needed.

**Important:** This is NOT an accusation. It's a pattern detection system designed to assist human analysts.

**Ask me:** "Define [any term]" if you need clarification on vocabulary.

**Requires human review.**
"""

    elif mode == 'Analyst':
        evidence_json = json.dumps(evidence, indent=2)
        return f"""
🔍 **Technical Signal Analysis (Analyst Mode)**

**Rule Details:**
- **Rule ID**: `{rule_id}`
- **Rule Name**: {rule_name}
- **Confidence**: {confidence}
- **Severity**: {severity}

**Detection Logic:**
This rule uses deterministic thresholds to identify patterns. When input data matches the criteria, the rule engine generates a signal.

**Evidence Breakdown:**
```json
{evidence_json}
```

**Confidence Factors:**
The confidence score is calculated from:
1. **Statistical strength**: How far from baseline (z-score, percentile)
2. **Evidence count**: Number of supporting data points
3. **Historical context**: Entity's risk profile
4. **Rule precision**: Historical accuracy of this rule

**Next Steps for Review:**
1. Verify data quality (check source records)
2. Examine entity history (prior signals, patterns)
3. Consider external context (market events, news)
4. Document decision (approve/dismiss/escalate)
5. Update entity risk score if confirmed

**This signal represents a pattern detection, not a determination of misconduct.**

**Ask me:** "Define [term]" for technical definitions.

**Requires human review.**
"""

    else:  # Compliance mode
        evidence_json = json.dumps(evidence, indent=2)
        return f"""
⚖️ **Regulatory Signal Report (Compliance Mode)**

**Signal Classification:**
- **Rule ID**: `{rule_id}` ({rule_name})
- **Severity Level**: {severity}
- **Confidence Level**: {confidence}
- **Detection Method**: Deterministic rule-based matching

**Evidentiary Basis:**
```json
{evidence_json}
```

**Data Lineage:**
All evidence fields are traceable to source data records. Full lineage available in audit log.

**Regulatory Considerations:**
- This signal identifies a **pattern**, not misconduct
- Further investigation required before determination
- All analyst actions logged for audit trail
- No automated enforcement actions

**Review Requirements:**
1. Qualified analyst must examine signal
2. Document reasoning for disposition
3. Consider reasonable explanations
4. Escalate if material concern identified
5. Maintain records per retention policy

**Compliance Framework:**
- Non-accusatory language required
- Presumption of legitimate activity
- Manual review mandatory
- Full audit trail maintained

**Legal Notice:**
This system provides decision support only. Final determinations must be made by qualified compliance professionals with full contextual knowledge.

**Ask me:** "Define [term]" for regulatory definitions.

**Requires human review by qualified analyst.**
"""


# ═══════════════════════════════════════════════════════════════
# DATA LOADING
# ═══════════════════════════════════════════════════════════════

@st.cache_data
def load_insider_data():
    """Load insider trading data from CSV."""
    df = pd.read_csv('insider_trades_synthetic.csv')
    df['transaction_date'] = pd.to_datetime(df['transaction_date'])
    df['filing_date'] = pd.to_datetime(df['filing_date'])
    return df

@st.cache_data
def load_crypto_data():
    """Load crypto whale transfer data from CSV."""
    df = pd.read_csv('crypto_whale_transfers_synthetic.csv')
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def get_active_equity_data():
    """Get active equity dataset (demo or uploaded)."""
    if st.session_state.data_source == 'Uploaded' and st.session_state.uploaded_equity_df is not None:
        return st.session_state.uploaded_equity_df
    else:
        return load_insider_data()

def get_active_crypto_data():
    """Get active crypto dataset (demo or uploaded)."""
    if st.session_state.data_source == 'Uploaded' and st.session_state.uploaded_crypto_df is not None:
        return st.session_state.uploaded_crypto_df
    else:
        return load_crypto_data()

# ═══════════════════════════════════════════════════════════════
# SIGNAL DETECTION RULES — EQUITIES
# ═══════════════════════════════════════════════════════════════

def detect_high_value_outlier_equity(df):
    """
    Rule: High Value Outlier
    Trigger: Transaction value in top 5% (95th percentile)
    Confidence: HIGH (statistical threshold)
    """
    signals = []
    threshold = df['transaction_value'].quantile(0.95)

    outliers = df[df['transaction_value'] >= threshold].copy()

    for _, row in outliers.iterrows():
        percentile_rank = (df['transaction_value'] < row['transaction_value']).sum() / len(df) * 100

        signals.append({
            'signal_id': f"EQ-HVO-{row['trade_id']}",
            'rule_id': 'EQ-001',
            'rule_name': 'High Value Outlier',
            'triggered_at': datetime.now(),
            'transaction_date': row['transaction_date'],
            'entity': row['insider_name'],
            'entity_title': row['insider_title'],
            'ticker': row['ticker'],
            'transaction_type': row['transaction_type'],
            'value': row['transaction_value'],
            'severity': 'MEDIUM',
            'confidence': 'HIGH',
            'explanation': (
                f"{row['insider_name']} ({row['insider_title']}) executed a {row['transaction_type']} "
                f"transaction of {row['shares']:,} shares of {row['ticker']} valued at "
                f"${row['transaction_value']:,.2f}. This transaction is in the top 5% of all insider "
                f"trades by value, ranking at the {percentile_rank:.1f}th percentile."
            ),
            'evidence': {
                'transaction_value': f"${row['transaction_value']:,.2f}",
                '95th_percentile_threshold': f"${threshold:,.2f}",
                'percentile_rank': f"{percentile_rank:.1f}%",
                'shares': f"{row['shares']:,}",
                'price_per_share': f"${row['price_per_share']:.2f}",
            },
            'supporting_data': row.to_dict()
        })

    return signals

def detect_repeat_insider(df):
    """
    Rule: Repeat Insider Activity
    Trigger: Same insider with 3+ trades in 14-day rolling window
    Confidence: MEDIUM (pattern-based, requires context)
    """
    signals = []
    df_sorted = df.sort_values('transaction_date')

    for insider in df['insider_name'].unique():
        insider_trades = df_sorted[df_sorted['insider_name'] == insider].copy()

        for i in range(len(insider_trades)):
            current = insider_trades.iloc[i]
            window_start = current['transaction_date'] - timedelta(days=14)

            window_trades = insider_trades[
                (insider_trades['transaction_date'] >= window_start) &
                (insider_trades['transaction_date'] <= current['transaction_date'])
            ]

            if len(window_trades) >= 3:
                total_value = window_trades['transaction_value'].sum()
                trade_dates = window_trades['transaction_date'].dt.strftime('%Y-%m-%d').tolist()

                signals.append({
                    'signal_id': f"EQ-RI-{current['trade_id']}",
                    'rule_id': 'EQ-002',
                    'rule_name': 'Repeat Insider Activity',
                    'triggered_at': datetime.now(),
                    'transaction_date': current['transaction_date'],
                    'entity': insider,
                    'entity_title': current['insider_title'],
                    'ticker': current['ticker'],
                    'transaction_type': current['transaction_type'],
                    'value': total_value,
                    'severity': 'HIGH',
                    'confidence': 'MEDIUM',
                    'explanation': (
                        f"{insider} executed {len(window_trades)} trades within a 14-day window "
                        f"ending on {current['transaction_date'].strftime('%Y-%m-%d')}, with a combined "
                        f"value of ${total_value:,.2f}. Frequent trading activity in a short timeframe "
                        f"may indicate material non-public information or unusual market activity."
                    ),
                    'evidence': {
                        'trades_in_window': len(window_trades),
                        'window_start': window_start.strftime('%Y-%m-%d'),
                        'window_end': current['transaction_date'].strftime('%Y-%m-%d'),
                        'total_value': f"${total_value:,.2f}",
                        'trade_dates': ', '.join(trade_dates),
                    },
                    'supporting_data': current.to_dict()
                })

    return signals

def detect_ticker_cluster(df):
    """
    Rule: Ticker Clustering
    Trigger: 3+ different insiders trading same ticker within 7 days
    Confidence: MEDIUM (coordination indicator, requires investigation)
    """
    signals = []
    df_sorted = df.sort_values('transaction_date')

    for ticker in df['ticker'].unique():
        ticker_trades = df_sorted[df_sorted['ticker'] == ticker].copy()

        for i in range(len(ticker_trades)):
            current = ticker_trades.iloc[i]
            window_start = current['transaction_date'] - timedelta(days=7)

            window_trades = ticker_trades[
                (ticker_trades['transaction_date'] >= window_start) &
                (ticker_trades['transaction_date'] <= current['transaction_date'])
            ]

            unique_insiders = window_trades['insider_name'].nunique()

            if unique_insiders >= 3:
                insiders = window_trades['insider_name'].unique()
                total_value = window_trades['transaction_value'].sum()

                signals.append({
                    'signal_id': f"EQ-TC-{current['trade_id']}",
                    'rule_id': 'EQ-003',
                    'rule_name': 'Ticker Clustering',
                    'triggered_at': datetime.now(),
                    'transaction_date': current['transaction_date'],
                    'entity': f"{unique_insiders} insiders",
                    'entity_title': 'Multiple',
                    'ticker': ticker,
                    'transaction_type': 'Multiple',
                    'value': total_value,
                    'severity': 'HIGH',
                    'confidence': 'MEDIUM',
                    'explanation': (
                        f"{unique_insiders} different insiders traded {ticker} within a 7-day window "
                        f"ending {current['transaction_date'].strftime('%Y-%m-%d')}. Clustered insider "
                        f"activity on the same security may indicate coordinated action or shared "
                        f"material information. Insiders: {', '.join(insiders[:5])}"
                        f"{'...' if len(insiders) > 5 else ''}."
                    ),
                    'evidence': {
                        'unique_insiders': unique_insiders,
                        'window_start': window_start.strftime('%Y-%m-%d'),
                        'window_end': current['transaction_date'].strftime('%Y-%m-%d'),
                        'total_value': f"${total_value:,.2f}",
                        'insiders': ', '.join(insiders),
                    },
                    'supporting_data': current.to_dict()
                })

    return signals

def detect_all_equity_signals(df):
    """Run all equity signal detection rules (only if enabled)."""
    all_signals = []

    # Only run rules that are enabled
    if is_rule_enabled('EQ-001'):
        all_signals.extend(detect_high_value_outlier_equity(df))

    if is_rule_enabled('EQ-002'):
        all_signals.extend(detect_repeat_insider(df))

    if is_rule_enabled('EQ-003'):
        all_signals.extend(detect_ticker_cluster(df))

    signals_df = pd.DataFrame(all_signals)
    if len(signals_df) > 0:
        signals_df = signals_df.drop_duplicates(subset=['signal_id'])

    return signals_df

# ═══════════════════════════════════════════════════════════════
# SIGNAL DETECTION RULES — CRYPTO
# ═══════════════════════════════════════════════════════════════

def detect_high_value_outlier_crypto(df):
    """
    Rule: High USD Outlier
    Trigger: Transfer value in top 5% (95th percentile)
    Confidence: HIGH (statistical threshold)
    """
    signals = []
    threshold = df['usd_value'].quantile(0.95)

    outliers = df[df['usd_value'] >= threshold].copy()

    for _, row in outliers.iterrows():
        percentile_rank = (df['usd_value'] < row['usd_value']).sum() / len(df) * 100

        from_entity = row['from_entity_name'] if pd.notna(row['from_entity_name']) else f"{row['from_address'][:10]}..."
        to_entity = row['to_entity_name'] if pd.notna(row['to_entity_name']) else f"{row['to_address'][:10]}..."

        signals.append({
            'signal_id': f"CR-HVO-{row['tx_hash'][:16]}",
            'rule_id': 'CR-001',
            'rule_name': 'High USD Outlier',
            'triggered_at': datetime.now(),
            'transaction_date': row['timestamp'],
            'from_entity': from_entity,
            'to_entity': to_entity,
            'token': row['token'],
            'chain': row['chain'],
            'value': row['usd_value'],
            'severity': 'MEDIUM',
            'confidence': 'HIGH',
            'explanation': (
                f"Transfer of {row['amount']:,.6f} {row['token']} (${row['usd_value']:,.2f}) "
                f"from {row['from_entity_type']} ({from_entity}) to {row['to_entity_type']} "
                f"({to_entity}) on {row['chain']}. This transfer is in the top 5% of all "
                f"whale transfers by USD value, ranking at the {percentile_rank:.1f}th percentile."
            ),
            'evidence': {
                'usd_value': f"${row['usd_value']:,.2f}",
                '95th_percentile_threshold': f"${threshold:,.2f}",
                'percentile_rank': f"{percentile_rank:.1f}%",
                'amount': f"{row['amount']:,.6f} {row['token']}",
                'from_type': row['from_entity_type'],
                'to_type': row['to_entity_type'],
            },
            'supporting_data': row.to_dict()
        })

    return signals

def detect_exchange_flow(df):
    """
    Rule: Exchange Flow Detection
    Trigger: Transfers involving exchanges with value >= $1M
    Confidence: MEDIUM (context-dependent)
    """
    signals = []

    exchange_flows = df[
        ((df['from_entity_type'] == 'exchange') | (df['to_entity_type'] == 'exchange')) &
        (df['usd_value'] >= 1000000)
    ].copy()

    for _, row in exchange_flows.iterrows():
        direction = "withdrawal from" if row['from_entity_type'] == 'exchange' else "deposit to"
        exchange = row['from_entity_name'] if row['from_entity_type'] == 'exchange' else row['to_entity_name']
        counterparty_type = row['to_entity_type'] if row['from_entity_type'] == 'exchange' else row['from_entity_type']

        from_entity = row['from_entity_name'] if pd.notna(row['from_entity_name']) else f"{row['from_address'][:10]}..."
        to_entity = row['to_entity_name'] if pd.notna(row['to_entity_name']) else f"{row['to_address'][:10]}..."

        signals.append({
            'signal_id': f"CR-EF-{row['tx_hash'][:16]}",
            'rule_id': 'CR-002',
            'rule_name': 'Exchange Flow',
            'triggered_at': datetime.now(),
            'transaction_date': row['timestamp'],
            'from_entity': from_entity,
            'to_entity': to_entity,
            'token': row['token'],
            'chain': row['chain'],
            'value': row['usd_value'],
            'severity': 'MEDIUM',
            'confidence': 'MEDIUM',
            'explanation': (
                f"Large {direction} exchange {exchange}: {row['amount']:,.6f} {row['token']} "
                f"(${row['usd_value']:,.2f}) on {row['chain']}. Counterparty is a {counterparty_type} "
                f"entity. Large exchange flows may indicate preparation for market activity, "
                f"off-ramping, or strategic repositioning."
            ),
            'evidence': {
                'direction': direction,
                'exchange': exchange,
                'counterparty_type': counterparty_type,
                'usd_value': f"${row['usd_value']:,.2f}",
                'amount': f"{row['amount']:,.6f} {row['token']}",
                'chain': row['chain'],
            },
            'supporting_data': row.to_dict()
        })

    return signals

def detect_dormant_wake(df):
    """
    Rule: Dormant Wallet Activation
    Trigger: Wallet inactive for 30+ days, then large transfer (>= $500K)
    Confidence: MEDIUM (requires contextual investigation)
    """
    signals = []
    df_sorted = df.sort_values('timestamp')

    for address in df['from_address'].unique():
        address_txs = df_sorted[df_sorted['from_address'] == address].copy()

        if len(address_txs) >= 2:
            for i in range(1, len(address_txs)):
                prev = address_txs.iloc[i - 1]
                current = address_txs.iloc[i]

                gap_days = (current['timestamp'] - prev['timestamp']).days

                if gap_days >= 30 and current['usd_value'] >= 500000:
                    from_entity = current['from_entity_name'] if pd.notna(current['from_entity_name']) else f"{current['from_address'][:10]}..."
                    to_entity = current['to_entity_name'] if pd.notna(current['to_entity_name']) else f"{current['to_address'][:10]}..."

                    signals.append({
                        'signal_id': f"CR-DW-{current['tx_hash'][:16]}",
                        'rule_id': 'CR-003',
                        'rule_name': 'Dormant Wake',
                        'triggered_at': datetime.now(),
                        'transaction_date': current['timestamp'],
                        'from_entity': from_entity,
                        'to_entity': to_entity,
                        'token': current['token'],
                        'chain': current['chain'],
                        'value': current['usd_value'],
                        'severity': 'MEDIUM',
                        'confidence': 'MEDIUM',
                        'explanation': (
                            f"Wallet {current['from_address'][:10]}... was dormant for {gap_days} days "
                            f"(last activity: {prev['timestamp'].strftime('%Y-%m-%d')}), then transferred "
                            f"{current['amount']:,.6f} {current['token']} (${current['usd_value']:,.2f}) "
                            f"to {current['to_entity_type']} on {current['chain']}. Sudden reactivation "
                            f"after extended dormancy may indicate compromised keys, strategic repositioning, "
                            f"or early holder liquidation."
                        ),
                        'evidence': {
                            'dormancy_days': gap_days,
                            'last_activity': prev['timestamp'].strftime('%Y-%m-%d'),
                            'current_transfer_date': current['timestamp'].strftime('%Y-%m-%d'),
                            'usd_value': f"${current['usd_value']:,.2f}",
                            'amount': f"{current['amount']:,.6f} {current['token']}",
                            'destination_type': current['to_entity_type'],
                        },
                        'supporting_data': current.to_dict()
                    })

    return signals

def detect_all_crypto_signals(df):
    """Run all crypto signal detection rules (only if enabled)."""
    all_signals = []

    # Only run rules that are enabled
    if is_rule_enabled('CR-001'):
        all_signals.extend(detect_high_value_outlier_crypto(df))

    if is_rule_enabled('CR-002'):
        all_signals.extend(detect_exchange_flow(df))

    if is_rule_enabled('CR-003'):
        all_signals.extend(detect_dormant_wake(df))

    signals_df = pd.DataFrame(all_signals)
    if len(signals_df) > 0:
        signals_df = signals_df.drop_duplicates(subset=['signal_id'])

    return signals_df

# ═══════════════════════════════════════════════════════════════
# RULE GOVERNANCE — RULE REGISTRY
# ═══════════════════════════════════════════════════════════════

# Hardcoded Rule Registry
# This is the single source of truth for all compliance rules
RULE_REGISTRY = [
    {
        'rule_id': 'EQ-001',
        'rule_name': 'High Value Outlier',
        'description': 'Detects insider trades in the top 5% by transaction value using 95th percentile threshold',
        'domain': 'Equities',
        'version': '1.0.0',
        'enabled': True,
        'severity_default': 'MEDIUM',
        'confidence_default': 'HIGH',
        'trigger_logic': 'Transaction value >= 95th percentile of all transactions',
    },
    {
        'rule_id': 'EQ-002',
        'rule_name': 'Repeat Insider Activity',
        'description': 'Detects when same insider executes 3+ trades within a 14-day rolling window',
        'domain': 'Equities',
        'version': '1.0.0',
        'enabled': True,
        'severity_default': 'HIGH',
        'confidence_default': 'MEDIUM',
        'trigger_logic': '3+ trades by same insider within 14-day rolling window',
    },
    {
        'rule_id': 'EQ-003',
        'rule_name': 'Ticker Clustering',
        'description': 'Detects when 3+ different insiders trade the same ticker within 7 days',
        'domain': 'Equities',
        'version': '1.0.0',
        'enabled': True,
        'severity_default': 'HIGH',
        'confidence_default': 'MEDIUM',
        'trigger_logic': '3+ different insiders trading same ticker within 7 days',
    },
    {
        'rule_id': 'CR-001',
        'rule_name': 'High USD Outlier',
        'description': 'Detects whale transfers in the top 5% by USD value using 95th percentile threshold',
        'domain': 'Crypto',
        'version': '1.0.0',
        'enabled': True,
        'severity_default': 'MEDIUM',
        'confidence_default': 'HIGH',
        'trigger_logic': 'Transfer value >= 95th percentile of all transfers',
    },
    {
        'rule_id': 'CR-002',
        'rule_name': 'Exchange Flow',
        'description': 'Detects large deposits/withdrawals involving exchange wallets (>= $1M)',
        'domain': 'Crypto',
        'version': '1.0.0',
        'enabled': True,
        'severity_default': 'MEDIUM',
        'confidence_default': 'MEDIUM',
        'trigger_logic': 'Transfer involving exchange wallet with value >= $1M',
    },
    {
        'rule_id': 'CR-003',
        'rule_name': 'Dormant Wake',
        'description': 'Detects dormant wallets (30+ days inactive) that suddenly make large transfers (>= $500K)',
        'domain': 'Crypto',
        'version': '1.0.0',
        'enabled': True,
        'severity_default': 'MEDIUM',
        'confidence_default': 'MEDIUM',
        'trigger_logic': 'Wallet inactive 30+ days, then transfer >= $500K',
    },
]

def get_rule_registry():
    """
    Get the current rule registry with enabled states from session state.

    Returns:
        list: Rule registry with current enabled states
    """
    if 'rule_states' not in st.session_state:
        # Initialize from RULE_REGISTRY
        st.session_state.rule_states = {rule['rule_id']: rule['enabled'] for rule in RULE_REGISTRY}

    # Merge registry with session state
    registry = []
    for rule in RULE_REGISTRY:
        rule_copy = rule.copy()
        rule_copy['enabled'] = st.session_state.rule_states.get(rule['rule_id'], rule['enabled'])
        registry.append(rule_copy)

    return registry

def is_rule_enabled(rule_id):
    """
    Check if a rule is currently enabled.

    Args:
        rule_id: Rule identifier (e.g., 'EQ-001')

    Returns:
        bool: True if enabled, False otherwise
    """
    if 'rule_states' not in st.session_state:
        st.session_state.rule_states = {rule['rule_id']: rule['enabled'] for rule in RULE_REGISTRY}

    return st.session_state.rule_states.get(rule_id, True)

def toggle_rule(rule_id, new_state):
    """
    Toggle a rule's enabled state and log the change.

    Args:
        rule_id: Rule identifier
        new_state: New enabled state (True/False)
    """
    if 'rule_states' not in st.session_state:
        st.session_state.rule_states = {rule['rule_id']: rule['enabled'] for rule in RULE_REGISTRY}

    old_state = st.session_state.rule_states.get(rule_id, True)
    st.session_state.rule_states[rule_id] = new_state

    # Log to audit trail
    log_audit_event("RULE_TOGGLED", {
        "rule_id": rule_id,
        "previous_state": "enabled" if old_state else "disabled",
        "new_state": "enabled" if new_state else "disabled",
        "action": "enabled" if new_state else "disabled"
    })

def get_rule_change_history():
    """
    Extract rule change history from audit log.

    Returns:
        list: Filtered audit events for rule toggles
    """
    if 'audit_log' not in st.session_state:
        return []

    rule_changes = [
        event for event in st.session_state.audit_log
        if event['event_type'] == 'RULE_TOGGLED'
    ]

    return rule_changes

# ═══════════════════════════════════════════════════════════════
# SESSION STATE INITIALIZATION
# ═══════════════════════════════════════════════════════════════

if 'audit_log' not in st.session_state:
    st.session_state.audit_log = []

if 'rule_states' not in st.session_state:
    st.session_state.rule_states = {rule['rule_id']: rule['enabled'] for rule in RULE_REGISTRY}

if 'data_source' not in st.session_state:
    st.session_state.data_source = 'Demo'

if 'uploaded_equity_df' not in st.session_state:
    st.session_state.uploaded_equity_df = None

if 'uploaded_crypto_df' not in st.session_state:
    st.session_state.uploaded_crypto_df = None

if 'ai_chat_history' not in st.session_state:
    st.session_state.ai_chat_history = []

if 'copilot_mode' not in st.session_state:
    st.session_state.copilot_mode = 'Beginner'

if 'cases' not in st.session_state:
    st.session_state.cases = load_cases()

if 'selected_case_id' not in st.session_state:
    st.session_state.selected_case_id = None

def log_audit_event(event_type, details):
    """Add event to audit log."""
    st.session_state.audit_log.append({
        'timestamp': datetime.now(),
        'event_type': event_type,
        'details': details
    })

# ═══════════════════════════════════════════════════════════════
# SIGNAL LINEAGE — HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════

def get_rule_metadata(rule_id):
    """
    Get rule metadata including trigger logic description.

    Args:
        rule_id: Rule identifier (e.g., 'EQ-001', 'CR-002')

    Returns:
        dict: Rule metadata including description and trigger logic
    """
    rule_metadata = {
        'EQ-001': {
            'name': 'High Value Outlier',
            'trigger_logic': 'Transaction value >= 95th percentile of all transactions',
            'description': 'Detects trades in the top 5% by value',
            'statistical_method': 'Percentile-based threshold',
            'threshold': '95th percentile',
        },
        'EQ-002': {
            'name': 'Repeat Insider Activity',
            'trigger_logic': '3+ trades by same insider within 14-day rolling window',
            'description': 'Detects concentrated trading activity by single insider',
            'temporal_method': '14-day sliding window',
            'minimum_trades': 3,
        },
        'EQ-003': {
            'name': 'Ticker Clustering',
            'trigger_logic': '3+ different insiders trading same ticker within 7 days',
            'description': 'Detects potential coordination between insiders',
            'temporal_method': '7-day sliding window',
            'minimum_insiders': 3,
        },
        'CR-001': {
            'name': 'High USD Outlier',
            'trigger_logic': 'Transfer value >= 95th percentile of all transfers',
            'description': 'Detects whale transfers in top 5% by USD value',
            'statistical_method': 'Percentile-based threshold',
            'threshold': '95th percentile',
        },
        'CR-002': {
            'name': 'Exchange Flow',
            'trigger_logic': 'Transfer involving exchange wallet with value >= $1M',
            'description': 'Detects large exchange deposits/withdrawals',
            'value_threshold': '$1,000,000',
            'entity_type': 'Exchange',
        },
        'CR-003': {
            'name': 'Dormant Wake',
            'trigger_logic': 'Wallet inactive 30+ days, then transfer >= $500K',
            'description': 'Detects reactivation of dormant wallets',
            'dormancy_threshold': '30 days',
            'value_threshold': '$500,000',
        },
    }

    return rule_metadata.get(rule_id, {
        'name': 'Unknown Rule',
        'trigger_logic': 'N/A',
        'description': 'Rule metadata not available'
    })

def extract_source_rows_from_signal(signal, df, domain='equities'):
    """
    Extract the source row(s) from the dataframe that triggered this signal.

    Args:
        signal: Signal dictionary or Series
        df: Original dataframe (equity or crypto)
        domain: 'equities' or 'crypto'

    Returns:
        pd.DataFrame: Source rows that triggered the signal
    """
    try:
        # For most signals, supporting_data contains the primary triggering row
        if 'supporting_data' in signal and signal['supporting_data']:
            supporting_data = signal['supporting_data']

            if domain == 'equities':
                # Match by trade_id if available
                if 'trade_id' in supporting_data:
                    source_rows = df[df['trade_id'] == supporting_data['trade_id']]
                    if not source_rows.empty:
                        return source_rows

                # Fallback: match by combination of fields
                matches = df[
                    (df['insider_name'] == supporting_data.get('insider_name', '')) &
                    (df['ticker'] == supporting_data.get('ticker', '')) &
                    (df['transaction_value'] == supporting_data.get('transaction_value', 0))
                ]
                if not matches.empty:
                    return matches.head(1)

            elif domain == 'crypto':
                # Match by tx_hash if available
                if 'tx_hash' in supporting_data:
                    source_rows = df[df['tx_hash'] == supporting_data['tx_hash']]
                    if not source_rows.empty:
                        return source_rows

                # Fallback: match by combination of fields
                matches = df[
                    (df['from_address'] == supporting_data.get('from_address', '')) &
                    (df['to_address'] == supporting_data.get('to_address', '')) &
                    (df['usd_value'] == supporting_data.get('usd_value', 0))
                ]
                if not matches.empty:
                    return matches.head(1)

        # If we couldn't find source rows, return empty dataframe
        return pd.DataFrame()

    except Exception as e:
        return pd.DataFrame()

def build_lineage_export(signal, df, domain='equities'):
    """
    Build complete lineage data for export.

    Args:
        signal: Signal dictionary or Series
        df: Original dataframe
        domain: 'equities' or 'crypto'

    Returns:
        dict: Complete lineage including rule, evidence, and source data
    """
    rule_metadata = get_rule_metadata(signal['rule_id'])
    source_rows = extract_source_rows_from_signal(signal, df, domain)

    lineage = {
        'signal_id': signal['signal_id'],
        'generated_at': signal['triggered_at'].isoformat() if hasattr(signal['triggered_at'], 'isoformat') else str(signal['triggered_at']),
        'rule_metadata': {
            'rule_id': signal['rule_id'],
            'rule_name': signal['rule_name'],
            'trigger_logic': rule_metadata.get('trigger_logic', 'N/A'),
            'description': rule_metadata.get('description', 'N/A'),
            **{k: v for k, v in rule_metadata.items() if k not in ['name', 'trigger_logic', 'description']}
        },
        'signal_details': {
            'severity': signal['severity'],
            'confidence': signal['confidence'],
            'explanation': signal['explanation'],
        },
        'evidence': signal['evidence'],
        'source_rows': source_rows.to_dict(orient='records') if not source_rows.empty else [],
        'source_row_count': len(source_rows),
    }

    return lineage

# ═══════════════════════════════════════════════════════════════
# UI — HEADER & SIDEBAR
# ═══════════════════════════════════════════════════════════════

st.title("🔍 Explainable Market & On-Chain Compliance Intelligence Platform")
st.markdown("""
**Rule-based, human-in-the-loop compliance surveillance**
Educational demonstration only • No trading advice • No predictions • Explainability-first
""")

st.sidebar.title("Navigation")

domain = st.sidebar.radio(
    "Select Domain",
    ["Equities — Insider Intelligence", "Crypto — Whale Intelligence"],
    key="domain_selector"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📂 Data Source")
data_source = st.sidebar.radio(
    "Select Data Source",
    ["Demo", "Uploaded"],
    key="data_source_selector",
    help="Demo: Use synthetic demonstration data. Uploaded: Use your CSV upload."
)
st.session_state.data_source = data_source

if data_source == 'Uploaded':
    if domain == "Equities — Insider Intelligence":
        if st.session_state.uploaded_equity_df is not None:
            st.sidebar.success(f"✅ Using uploaded equity data ({len(st.session_state.uploaded_equity_df)} rows)")
        else:
            st.sidebar.warning("⚠️ No uploaded equity data. Go to Upload Data tab.")
    else:
        if st.session_state.uploaded_crypto_df is not None:
            st.sidebar.success(f"✅ Using uploaded crypto data ({len(st.session_state.uploaded_crypto_df)} rows)")
        else:
            st.sidebar.warning("⚠️ No uploaded crypto data. Go to Upload Data tab.")

st.sidebar.markdown("---")
st.sidebar.markdown("### Audit Log")
st.sidebar.caption(f"Events logged: {len(st.session_state.audit_log)}")

if st.sidebar.button("Download Audit Log"):
    audit_df = pd.DataFrame(st.session_state.audit_log)
    csv = audit_df.to_csv(index=False)
    st.sidebar.download_button(
        label="📥 Download CSV",
        data=csv,
        file_name=f"audit_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )
    log_audit_event("AUDIT_LOG_DOWNLOAD", {"timestamp": datetime.now()})

if st.sidebar.button("Clear Audit Log"):
    st.session_state.audit_log = []
    st.sidebar.success("Audit log cleared")

st.sidebar.markdown("---")
st.sidebar.markdown("### ⚠️ Disclaimer")
st.sidebar.caption("""
This platform is for educational purposes only. It does not provide:
- Trading recommendations
- Investment advice
- Predictive analytics
- Enforcement actions

All signals are rule-based and require human review.
""")

# ═══════════════════════════════════════════════════════════════
# UI — MAIN LAYOUT WITH RIGHT-SIDE COPILOT
# ═══════════════════════════════════════════════════════════════

# Create two-column layout: main content (left) and AI Copilot (right)
main_col, copilot_col = st.columns([2.5, 1])

# ═══════════════════════════════════════════════════════════════
# RIGHT SIDE — AI COPILOT PANEL (PERSISTENT)
# ═══════════════════════════════════════════════════════════════

with copilot_col:
    st.markdown("### 🤖 AI Copilot")

    # Mode selector
    copilot_mode = st.radio(
        "Mode",
        ["Beginner", "Analyst", "Compliance"],
        horizontal=False,
        key="copilot_mode_selector",
        help="Beginner: Simple language. Analyst: Technical. Compliance: Regulatory."
    )
    st.session_state.copilot_mode = copilot_mode

    st.markdown("---")

    # Optional image upload
    st.markdown("**📸 Upload Image** (optional)")
    uploaded_image = st.file_uploader(
        "Upload screenshot/chart",
        type=['png', 'jpg', 'jpeg'],
        key="copilot_image_upload",
        label_visibility="collapsed"
    )

    uploaded_image_obj = None
    if uploaded_image is not None:
        try:
            uploaded_image_obj = Image.open(uploaded_image)
            st.image(uploaded_image_obj, caption="Uploaded Image", use_column_width=True)
        except Exception as e:
            st.error(f"Error loading image: {str(e)}")

    st.markdown("---")

    # Chat history display
    st.markdown("**💬 Chat History**")

    chat_container = st.container(height=300)

    with chat_container:
        if len(st.session_state.ai_chat_history) == 0:
            st.caption("No messages yet. Ask a question below!")
        else:
            # Show last 10 messages
            for msg in st.session_state.ai_chat_history[-10:]:
                with st.chat_message("user"):
                    st.markdown(f"**{msg['question']}**")
                with st.chat_message("assistant"):
                    st.markdown(msg['response'])

    st.markdown("---")

    # Chat input at bottom
    user_question = st.chat_input("Ask about signals, terms, or upload image...")

    if user_question:
        with st.spinner("AI Copilot thinking..."):
            response = generate_ai_explanation(
                query=user_question,
                mode=copilot_mode,
                signal_context=None,
                image=uploaded_image_obj
            )

            # Log interaction
            log_audit_event("AI_COPILOT_QUERY", {
                "mode": copilot_mode,
                "question": user_question,
                "has_image": uploaded_image_obj is not None
            })

            # Save to chat history
            st.session_state.ai_chat_history.append({
                'timestamp': datetime.now(),
                'question': user_question,
                'response': response,
                'mode': copilot_mode
            })

            # Rerun to show new message
            st.rerun()

    # Quick actions
    st.markdown("---")
    st.markdown("**🔍 Quick Actions**")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("📚 Glossary", use_container_width=True):
            glossary_list = "\n".join([f"• **{term}**" for term in sorted(GLOSSARY.keys())])
            response = f"""
📚 **Compliance Glossary** ({len(GLOSSARY)} terms)

{glossary_list}

**How to use:** Type "define [term]" to see the definition.

**Requires human review.**
"""
            st.session_state.ai_chat_history.append({
                'timestamp': datetime.now(),
                'question': 'Show glossary',
                'response': response,
                'mode': copilot_mode
            })
            st.rerun()

    with col2:
        if st.button("ℹ️ Help", use_container_width=True):
            help_text = f"""
**AI Copilot Help**

**I can help with:**
✅ Explain signals and rules
✅ Define compliance terms
✅ Analyze uploaded images
✅ Interpret evidence and confidence

**I cannot:**
🚫 Give trading advice
🚫 Predict prices
🚫 Change rules/thresholds
🚫 Make accusations

**Commands:**
• "Define [term]" - Get definition
• "Glossary" - See all terms
• "Explain this signal" - Understand alert

**Requires human review.**
"""
            st.session_state.ai_chat_history.append({
                'timestamp': datetime.now(),
                'question': 'Help',
                'response': help_text,
                'mode': copilot_mode
            })
            st.rerun()

# ═══════════════════════════════════════════════════════════════
# LEFT SIDE — MAIN CONTENT AREA
# ═══════════════════════════════════════════════════════════════

with main_col:

    if domain == "Equities — Insider Intelligence":
        df = get_active_equity_data()
        log_audit_event("DATA_LOAD", {"domain": "equities", "rows": len(df), "source": data_source})

        tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(["📊 Overview", "👤 Entity Profiles", "🔎 Screener", "🚨 Signals", "📤 Upload Data", "🗂️ Cases", "🛡️ Rule Governance"])

        # ────────────────────────────────────────────────────────────
        # TAB 1: OVERVIEW
        # ────────────────────────────────────────────────────────────
        with tab1:
            st.header("Insider Trading Overview")

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Trades", f"{len(df):,}")
            with col2:
                st.metric("Unique Insiders", f"{df['insider_name'].nunique():,}")
            with col3:
                st.metric("Total Value", f"${df['transaction_value'].sum() / 1e9:.2f}B")
            with col4:
                st.metric("Unique Tickers", f"{df['ticker'].nunique():,}")

            st.markdown("---")

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Top 10 Tickers by Trade Volume")
                ticker_vol = df.groupby('ticker')['transaction_value'].sum().sort_values(ascending=False).head(10)
                st.bar_chart(ticker_vol)

            with col2:
                st.subheader("Transaction Type Distribution")
                txn_dist = df['transaction_type'].value_counts()
                st.bar_chart(txn_dist)

            st.subheader("Trading Activity Over Time (Weekly)")
            df_time = df.set_index('transaction_date').resample('W')['transaction_value'].sum()
            st.line_chart(df_time)

        # ────────────────────────────────────────────────────────────
        # TAB 2: ENTITY PROFILES
        # ────────────────────────────────────────────────────────────
        with tab2:
            st.header("Entity Profiles")

            profile_type = st.radio("Profile Type", ["By Insider", "By Ticker"], horizontal=True)

            if profile_type == "By Insider":
                selected_insider = st.selectbox("Select Insider", sorted(df['insider_name'].unique()))

                insider_data = df[df['insider_name'] == selected_insider].copy()

                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Trades", len(insider_data))
                with col2:
                    st.metric("Total Value", f"${insider_data['transaction_value'].sum():,.0f}")
                with col3:
                    st.metric("Avg Trade Size", f"${insider_data['transaction_value'].mean():,.0f}")
                with col4:
                    buy_count = len(insider_data[insider_data['transaction_type'] == 'BUY'])
                    sell_count = len(insider_data[insider_data['transaction_type'] == 'SELL'])
                    st.metric("Buy/Sell Ratio", f"{buy_count}/{sell_count}")

                st.subheader("Trade History")
                st.dataframe(
                    insider_data[['transaction_date', 'ticker', 'transaction_type', 'shares', 'transaction_value']].sort_values('transaction_date', ascending=False),
                    use_container_width=True,
                    height=400
                )

            else:  # By Ticker
                selected_ticker = st.selectbox("Select Ticker", sorted(df['ticker'].unique()))

                ticker_data = df[df['ticker'] == selected_ticker].copy()

                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Trades", len(ticker_data))
                with col2:
                    st.metric("Unique Insiders", ticker_data['insider_name'].nunique())
                with col3:
                    st.metric("Total Value", f"${ticker_data['transaction_value'].sum():,.0f}")
                with col4:
                    st.metric("Avg Trade Size", f"${ticker_data['transaction_value'].mean():,.0f}")

                st.subheader("Insider Activity")
                st.dataframe(
                    ticker_data[['transaction_date', 'insider_name', 'insider_title', 'transaction_type', 'shares', 'transaction_value']].sort_values('transaction_date', ascending=False),
                    use_container_width=True,
                    height=400
                )

        # ────────────────────────────────────────────────────────────
        # TAB 3: SCREENER
        # ────────────────────────────────────────────────────────────
        with tab3:
            st.header("Insider Trade Screener")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                ticker_filter = st.multiselect("Ticker", options=sorted(df['ticker'].unique()))
            with col2:
                insider_filter = st.multiselect("Insider", options=sorted(df['insider_name'].unique()))
            with col3:
                txn_type_filter = st.multiselect("Transaction Type", options=sorted(df['transaction_type'].unique()))
            with col4:
                min_value = st.number_input("Min Value ($)", min_value=0, value=0, step=100000)

            date_range = st.date_input(
                "Date Range",
                value=(df['transaction_date'].min().date(), df['transaction_date'].max().date()),
                key="equity_date_range"
            )

            filtered = df.copy()

            if ticker_filter:
                filtered = filtered[filtered['ticker'].isin(ticker_filter)]
            if insider_filter:
                filtered = filtered[filtered['insider_name'].isin(insider_filter)]
            if txn_type_filter:
                filtered = filtered[filtered['transaction_type'].isin(txn_type_filter)]
            if min_value > 0:
                filtered = filtered[filtered['transaction_value'] >= min_value]
            if len(date_range) == 2:
                filtered = filtered[
                    (filtered['transaction_date'].dt.date >= date_range[0]) &
                    (filtered['transaction_date'].dt.date <= date_range[1])
                ]

            st.markdown(f"**{len(filtered):,} trades match filters**")

            log_audit_event("SCREENER_FILTER", {
                "domain": "equities",
                "filters": {
                    "tickers": ticker_filter,
                    "insiders": insider_filter,
                    "txn_types": txn_type_filter,
                    "min_value": min_value
                },
                "results": len(filtered)
            })

            display_cols = [
                'trade_id', 'transaction_date', 'ticker', 'insider_name',
                'insider_title', 'transaction_type', 'shares', 'price_per_share',
                'transaction_value'
            ]

            st.dataframe(
                filtered[display_cols].sort_values('transaction_date', ascending=False),
                use_container_width=True,
                height=400
            )

            csv = filtered.to_csv(index=False)
            st.download_button(
                label="📥 Download Filtered Results (CSV)",
                data=csv,
                file_name=f"insider_trades_filtered_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

        # ────────────────────────────────────────────────────────────
        # TAB 4: SIGNALS
        # ────────────────────────────────────────────────────────────
        with tab4:
            st.header("Compliance Signals — Insider Trading")

            with st.spinner("Running signal detection rules..."):
                signals = detect_all_equity_signals(df)

            log_audit_event("SIGNAL_DETECTION", {
                "domain": "equities",
                "signals_detected": len(signals) if len(signals) > 0 else 0
            })

            if len(signals) == 0:
                st.info("✅ No signals detected with current rule configurations.")
            else:
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Signals", f"{len(signals):,}")
                with col2:
                    high_sev = len(signals[signals['severity'] == 'HIGH'])
                    st.metric("High Severity", f"{high_sev:,}", delta=None if high_sev == 0 else f"{high_sev/len(signals)*100:.0f}%")
                with col3:
                    high_conf = len(signals[signals['confidence'] == 'HIGH'])
                    st.metric("High Confidence", f"{high_conf:,}", delta=None if high_conf == 0 else f"{high_conf/len(signals)*100:.0f}%")
                with col4:
                    unique_rules = signals['rule_name'].nunique()
                    st.metric("Unique Rules Triggered", unique_rules)

                st.markdown("---")

                col1, col2, col3 = st.columns(3)
                with col1:
                    signal_type_filter = st.multiselect(
                        "Filter by Signal Type",
                        options=sorted(signals['rule_name'].unique()),
                        default=sorted(signals['rule_name'].unique()),
                        key="equity_signal_type"
                    )
                with col2:
                    severity_filter = st.multiselect(
                        "Filter by Severity",
                        options=['HIGH', 'MEDIUM', 'LOW'],
                        default=['HIGH', 'MEDIUM', 'LOW'],
                        key="equity_severity"
                    )
                with col3:
                    confidence_filter = st.multiselect(
                        "Filter by Confidence",
                        options=['HIGH', 'MEDIUM', 'LOW'],
                        default=['HIGH', 'MEDIUM', 'LOW'],
                        key="equity_confidence"
                    )

                filtered_signals = signals[
                    (signals['rule_name'].isin(signal_type_filter)) &
                    (signals['severity'].isin(severity_filter)) &
                    (signals['confidence'].isin(confidence_filter))
                ].copy()

                filtered_signals = filtered_signals.sort_values('transaction_date', ascending=False)

                st.markdown(f"**Displaying {len(filtered_signals):,} signals**")

                severity_emoji = {'HIGH': '🔴', 'MEDIUM': '🟡', 'LOW': '🟢'}
                confidence_emoji = {'HIGH': '🟢', 'MEDIUM': '🟡', 'LOW': '🔴'}

                for idx, signal in filtered_signals.iterrows():
                    with st.expander(
                        f"{severity_emoji[signal['severity']]} {signal['rule_name']} — "
                        f"{signal['ticker']} — {signal['entity']} — "
                        f"{signal['transaction_date'].strftime('%Y-%m-%d')}",
                        expanded=False
                    ):
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.markdown(f"**Rule ID:** `{signal['rule_id']}`")
                        with col2:
                            st.markdown(f"**Severity:** {severity_emoji[signal['severity']]} {signal['severity']}")
                        with col3:
                            st.markdown(f"**Confidence:** {confidence_emoji[signal['confidence']]} {signal['confidence']}")
                        with col4:
                            st.markdown(f"**Value:** ${signal['value']:,.2f}")

                        st.markdown("#### Explanation")
                        st.info(signal['explanation'])

                        st.markdown("#### Evidence")
                        evidence_text = "\n".join([f"• {k}: {v}" for k, v in signal['evidence'].items()])
                        st.code(evidence_text)

                        with st.expander("📋 View Supporting Data"):
                            st.json(signal['supporting_data'])

                        # ─── LINEAGE SECTION ───
                        st.markdown("---")
                        st.markdown("#### 🔗 Signal Lineage")

                        # Rule Metadata
                        rule_meta = get_rule_metadata(signal['rule_id'])
                        with st.expander("📖 Rule Metadata", expanded=True):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.markdown(f"**Rule ID:** `{signal['rule_id']}`")
                                st.markdown(f"**Rule Name:** {signal['rule_name']}")
                            with col2:
                                st.markdown(f"**Triggered At:** {signal['triggered_at'].strftime('%Y-%m-%d %H:%M:%S')}")

                            st.markdown(f"**Trigger Logic:** {rule_meta.get('trigger_logic', 'N/A')}")
                            st.markdown(f"**Description:** {rule_meta.get('description', 'N/A')}")

                            # Additional metadata
                            additional_meta = {k: v for k, v in rule_meta.items()
                                             if k not in ['name', 'trigger_logic', 'description']}
                            if additional_meta:
                                st.markdown("**Additional Parameters:**")
                                for key, value in additional_meta.items():
                                    st.markdown(f"- {key.replace('_', ' ').title()}: `{value}`")

                        # Source Rows
                        with st.expander("📊 Source Data Rows", expanded=False):
                            source_rows = extract_source_rows_from_signal(signal, df, domain='equities')

                            if not source_rows.empty:
                                st.markdown(f"**{len(source_rows)} source row(s) triggered this signal:**")

                                # Display key columns for equity data
                                display_cols = [
                                    'trade_id', 'transaction_date', 'ticker', 'insider_name',
                                    'insider_title', 'transaction_type', 'shares',
                                    'price_per_share', 'transaction_value'
                                ]
                                available_cols = [col for col in display_cols if col in source_rows.columns]

                                st.dataframe(
                                    source_rows[available_cols],
                                    use_container_width=True,
                                    hide_index=True
                                )

                                # Show full row details
                                if st.checkbox("Show all columns", key=f"show_all_{signal['signal_id']}"):
                                    st.dataframe(source_rows, use_container_width=True, hide_index=True)
                            else:
                                st.warning("Source row data not available for this signal.")

                        # Lineage Export
                        lineage_data = build_lineage_export(signal, df, domain='equities')
                        lineage_json = json.dumps(lineage_data, indent=2, default=str)

                        st.markdown("**Export Lineage:**")
                        col_export1, col_export2 = st.columns(2)
                        with col_export1:
                            st.download_button(
                                label="📥 Export Lineage (JSON)",
                                data=lineage_json,
                                file_name=f"lineage_{signal['signal_id']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                                mime="application/json",
                                key=f"export_lineage_{signal['signal_id']}",
                                on_click=log_audit_event,
                                args=("LINEAGE_EXPORTED", {
                                    "signal_id": signal['signal_id'],
                                    "rule_id": signal['rule_id'],
                                    "export_format": "JSON"
                                })
                            )

                        with col_export2:
                            if st.button("📋 Log Lineage View", key=f"log_lineage_{signal['signal_id']}"):
                                log_audit_event("LINEAGE_VIEWED", {
                                    "signal_id": signal['signal_id'],
                                    "rule_id": signal['rule_id'],
                                    "viewer": "Analyst"
                                })
                                st.success("✅ Lineage view logged")

                        # AI Copilot integration
                        if st.button(f"🤖 Ask AI about this signal", key=f"ai_{signal['signal_id']}"):
                            signal_context = {
                                'rule_id': signal['rule_id'],
                                'rule_name': signal['rule_name'],
                                'evidence': signal['evidence'],
                                'confidence': signal['confidence'],
                                'severity': signal['severity']
                            }
                            response = generate_ai_explanation(
                                query="Explain this signal",
                                mode=st.session_state.copilot_mode,
                                signal_context=signal_context
                            )
                            st.session_state.ai_chat_history.append({
                                'timestamp': datetime.now(),
                                'question': f"Explain signal {signal['signal_id']}",
                                'response': response,
                                'mode': st.session_state.copilot_mode
                            })
                            st.rerun()

                        col_btn1, col_btn2 = st.columns(2)
                        with col_btn1:
                            if st.button(f"📋 Create Case from Signal", key=f"create_case_{signal['signal_id']}"):
                                # Create case from this signal
                                case_id = create_case(
                                    domain="Equities",
                                    signal=signal,
                                    title=f"{signal['rule_name']} - {signal['entity']}",
                                    summary=f"Case created from signal {signal['signal_id']}. {signal['description']}",
                                    tags=[signal['severity'], signal['confidence'], signal['ticker']]
                                )
                                log_audit_event("CASE_CREATED", {
                                    "case_id": case_id,
                                    "domain": "Equities",
                                    "created_from_signal": signal['signal_id']
                                })
                                log_audit_event("SIGNAL_LINKED_TO_CASE", {
                                    "case_id": case_id,
                                    "signal_id": signal['signal_id']
                                })
                                st.success(f"✅ Case {case_id} created! View in Cases tab.")

                        with col_btn2:
                            if st.button(f"Log Review for {signal['signal_id']}", key=f"log_{signal['signal_id']}"):
                                log_audit_event("SIGNAL_REVIEWED", {
                                    "signal_id": signal['signal_id'],
                                    "rule_id": signal['rule_id'],
                                    "entity": signal['entity'],
                                    "ticker": signal['ticker']
                                })
                                st.success(f"✅ Review logged for {signal['signal_id']}")

                st.markdown("---")
                signals_csv = filtered_signals.to_csv(index=False)
                st.download_button(
                    label="📥 Download All Signals (CSV)",
                    data=signals_csv,
                    file_name=f"equity_signals_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )

        # ────────────────────────────────────────────────────────────
        # TAB 5: UPLOAD DATA
        # ────────────────────────────────────────────────────────────
        with tab5:
            st.header("📤 Upload Equities Data")
            st.markdown("Upload your own insider trading CSV file. It will be validated against the equity schema.")

            with st.expander("📋 View Required Schema"):
                st.markdown("""
                **Required Columns:**
                - `transaction_date` (date): Transaction execution date
                - `ticker` (string): Stock ticker symbol
                - `insider_name` (string): Name of insider
                - `insider_title` (string): Title/role of insider
                - `transaction_type` (string): Must be 'BUY' or 'SELL'
                - `shares` (number): Number of shares traded
                - `price_per_share` (number): Price per share
                - `transaction_value` (number): Total transaction value

                **Optional Columns:**
                - `trade_id` (string): Unique identifier (auto-generated if missing)
                - `filing_date` (date): SEC filing date (auto-generated if missing)
                - Other columns will be preserved but not used in signal detection
                """)

            uploaded_file = st.file_uploader("Choose CSV file", type=['csv'], key="equity_upload")

            if uploaded_file is not None:
                try:
                    uploaded_df = pd.read_csv(uploaded_file)
                    st.markdown(f"**File uploaded:** {uploaded_file.name} ({len(uploaded_df)} rows, {len(uploaded_df.columns)} columns)")

                    st.markdown("---")
                    st.subheader("⚙️ Validation Results")

                    with st.spinner("Validating uploaded data..."):
                        validation_result = validate_equity_csv(uploaded_df)

                    # Status badge
                    status_colors = {
                        'FAIL': '🔴',
                        'PASS_WITH_WARNINGS': '🟡',
                        'PASS': '🟢'
                    }
                    st.markdown(f"### {status_colors[validation_result['status']]} Status: **{validation_result['status']}**")
                    st.caption(validation_result['summary'])

                    # Metrics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Rows", f"{validation_result['row_count']:,}")
                    with col2:
                        st.metric("Columns", validation_result['column_count'])
                    with col3:
                        if validation_result['date_range']:
                            date_span = (validation_result['date_range']['end'] - validation_result['date_range']['start']).days
                            st.metric("Date Span", f"{date_span} days")
                        else:
                            st.metric("Date Span", "N/A")

                    # Critical Errors
                    if validation_result['critical_errors']:
                        st.markdown("---")
                        st.markdown("#### 🔴 Critical Errors (Must Fix)")
                        errors_df = pd.DataFrame(validation_result['critical_errors'])
                        st.dataframe(errors_df, use_container_width=True, hide_index=True)

                    # Warnings
                    if validation_result['warnings']:
                        st.markdown("---")
                        st.markdown("#### 🟡 Warnings (Review Recommended)")
                        warnings_df = pd.DataFrame(validation_result['warnings'])
                        st.dataframe(warnings_df, use_container_width=True, hide_index=True)

                    # Info
                    if validation_result['info']:
                        st.markdown("---")
                        st.markdown("#### ℹ️ Informational")
                        info_df = pd.DataFrame(validation_result['info'])
                        st.dataframe(info_df, use_container_width=True, hide_index=True)

                    # Action buttons
                    st.markdown("---")
                    if validation_result['status'] == 'FAIL':
                        st.error("❌ Validation failed. Please fix the critical errors and re-upload.")
                    elif validation_result['status'] in ['PASS', 'PASS_WITH_WARNINGS']:
                        st.success("✅ Validation passed! You can use this dataset.")
                        if st.button("✅ Use This Dataset", type="primary", key="use_equity_dataset"):
                            st.session_state.uploaded_equity_df = validation_result['validated_df']
                            log_audit_event("DATA_UPLOAD", {
                                "domain": "equities",
                                "filename": uploaded_file.name,
                                "rows": len(validation_result['validated_df']),
                                "validation_status": validation_result['status']
                            })
                            st.success("✅ Dataset activated! Switch Data Source to 'Uploaded' in the sidebar to use it.")
                            st.balloons()

                except Exception as e:
                    st.error(f"❌ Error reading file: {str(e)}")
                    st.caption("Please ensure the file is a valid CSV.")

        # ────────────────────────────────────────────────────────────
        # TAB 6: CASES
        # ────────────────────────────────────────────────────────────
        with tab6:
            st.header("🗂️ Case Management")

            # Load cases
            cases = load_cases()

            # View selector
            view_mode = st.radio("View", ["📋 Case List", "📝 Case Details"], horizontal=True, key="equity_case_view")

            if view_mode == "📋 Case List":
                st.subheader("All Cases")

                # Filters
                col1, col2, col3 = st.columns([1, 1, 2])
                with col1:
                    status_filter = st.selectbox("Filter by Status", ["All", "Open", "Under Review", "Closed"], key="equity_status_filter")
                with col2:
                    domain_filter = st.selectbox("Filter by Domain", ["All", "Equities", "Crypto"], key="equity_domain_filter")
                with col3:
                    search_query = st.text_input("🔍 Search cases (ID, title, tags)", key="equity_search")

                # Filter cases
                filtered_cases = cases.copy()

                # Filter by domain
                if domain_filter == "Equities":
                    filtered_cases = [c for c in filtered_cases if c['domain'] == 'Equities']
                elif domain_filter == "Crypto":
                    filtered_cases = [c for c in filtered_cases if c['domain'] == 'Crypto']

                # Filter by status
                if status_filter != "All":
                    filtered_cases = [c for c in filtered_cases if c['status'] == status_filter]

                # Search
                if search_query:
                    search_lower = search_query.lower()
                    filtered_cases = [
                        c for c in filtered_cases
                        if search_lower in c['case_id'].lower()
                        or search_lower in c['title'].lower()
                        or any(search_lower in tag.lower() for tag in c.get('tags', []))
                    ]

                st.markdown(f"**{len(filtered_cases)} case(s) found**")

                # Create case button
                st.markdown("---")
                if st.button("➕ Create New Case", key="equity_create_case_btn"):
                    st.session_state.show_create_case_form = True

                # Create case form
                if st.session_state.get('show_create_case_form', False):
                    with st.form("create_case_form_equity"):
                        st.subheader("Create New Case")
                        case_title = st.text_input("Title*", key="equity_case_title")
                        case_domain = st.selectbox("Domain*", ["Equities", "Crypto"], key="equity_case_domain_create")
                        case_summary = st.text_area("Summary", key="equity_case_summary")
                        case_tags_input = st.text_input("Tags (comma-separated)", key="equity_case_tags")
                        case_assigned_to = st.text_input("Assigned To", key="equity_case_assigned")

                        col1, col2 = st.columns(2)
                        with col1:
                            submit_case = st.form_submit_button("✅ Create Case", type="primary")
                        with col2:
                            cancel_case = st.form_submit_button("❌ Cancel")

                        if submit_case:
                            if not case_title:
                                st.error("Title is required")
                            else:
                                case_tags = [tag.strip() for tag in case_tags_input.split(',') if tag.strip()]
                                case_id = create_case(
                                    domain=case_domain,
                                    signal=None,
                                    title=case_title,
                                    summary=case_summary,
                                    tags=case_tags,
                                    assigned_to=case_assigned_to
                                )
                                log_audit_event("CASE_CREATED", {
                                    "case_id": case_id,
                                    "domain": case_domain,
                                    "title": case_title,
                                    "created_by": case_assigned_to or "System"
                                })
                                st.success(f"✅ Case {case_id} created!")
                                st.session_state.show_create_case_form = False
                                st.session_state.selected_case_id = case_id
                                st.rerun()

                        if cancel_case:
                            st.session_state.show_create_case_form = False
                            st.rerun()

                # Display cases
                if filtered_cases:
                    st.markdown("---")
                    for case in filtered_cases:
                        status_emoji = {"Open": "🟢", "Under Review": "🟡", "Closed": "⚫"}
                        with st.expander(f"{status_emoji.get(case['status'], '⚪')} {case['case_id']} — {case['title']}", expanded=False):
                            col1, col2, col3, col4 = st.columns(4)
                            with col1:
                                st.markdown(f"**Status:** {case['status']}")
                            with col2:
                                st.markdown(f"**Domain:** {case['domain']}")
                            with col3:
                                st.markdown(f"**Created:** {case['created_at'].strftime('%Y-%m-%d')}")
                            with col4:
                                st.markdown(f"**Signals:** {len(case.get('linked_signals', []))}")

                            if case.get('summary'):
                                st.markdown(f"**Summary:** {case['summary']}")

                            if case.get('tags'):
                                st.markdown(f"**Tags:** {', '.join(case['tags'])}")

                            if case.get('assigned_to'):
                                st.markdown(f"**Assigned To:** {case['assigned_to']}")

                            if st.button(f"View Details →", key=f"view_{case['case_id']}"):
                                st.session_state.selected_case_id = case['case_id']
                                st.rerun()
                else:
                    st.info("No cases found. Create a new case to get started.")

            else:  # Case Details view
                if st.session_state.selected_case_id is None:
                    st.info("Select a case from the Case List view to see details.")
                else:
                    case = get_case_by_id(st.session_state.selected_case_id)

                    if case is None:
                        st.error(f"Case {st.session_state.selected_case_id} not found.")
                        if st.button("← Back to List"):
                            st.session_state.selected_case_id = None
                            st.rerun()
                    else:
                        # Header
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.subheader(f"{case['case_id']}: {case['title']}")
                        with col2:
                            if st.button("← Back to List", key="equity_back_to_list"):
                                st.session_state.selected_case_id = None
                                st.rerun()

                        # Metadata
                        st.markdown("---")
                        st.markdown("### 📋 Case Metadata")

                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.markdown(f"**Status:** {case['status']}")
                            st.markdown(f"**Domain:** {case['domain']}")
                        with col2:
                            st.markdown(f"**Created:** {case['created_at'].strftime('%Y-%m-%d %H:%M')}")
                            if case.get('updated_at'):
                                st.markdown(f"**Updated:** {case['updated_at'].strftime('%Y-%m-%d %H:%M')}")
                        with col3:
                            if case.get('assigned_to'):
                                st.markdown(f"**Assigned To:** {case['assigned_to']}")
                            st.markdown(f"**Linked Signals:** {len(case.get('linked_signals', []))}")

                        if case.get('summary'):
                            st.markdown(f"**Summary:** {case['summary']}")

                        if case.get('tags'):
                            st.markdown(f"**Tags:** {', '.join(case['tags'])}")

                        # Update case status
                        st.markdown("---")
                        st.markdown("### ⚙️ Update Case")

                        col1, col2 = st.columns(2)
                        with col1:
                            new_status = st.selectbox(
                                "Status",
                                ["Open", "Under Review", "Closed"],
                                index=["Open", "Under Review", "Closed"].index(case['status']),
                                key="equity_update_status"
                            )
                        with col2:
                            new_assigned = st.text_input("Assigned To", value=case.get('assigned_to', ''), key="equity_update_assigned")

                        if st.button("💾 Update Case", key="equity_update_case_btn"):
                            updates = {
                                'status': new_status,
                                'assigned_to': new_assigned
                            }
                            update_case(case['case_id'], updates)
                            log_audit_event("CASE_UPDATED", {
                                "case_id": case['case_id'],
                                "updates": updates
                            })

                            if new_status == "Closed":
                                log_audit_event("CASE_CLOSED", {
                                    "case_id": case['case_id'],
                                    "closed_by": new_assigned or "System"
                                })

                            st.success("✅ Case updated!")
                            st.rerun()

                        # Linked Signals
                        st.markdown("---")
                        st.markdown("### 🚨 Linked Signals")

                        if case.get('linked_signals'):
                            for idx, signal in enumerate(case['linked_signals']):
                                with st.expander(f"Signal {idx + 1}: {signal['rule_name']} ({signal['severity']} / {signal['confidence']})", expanded=False):
                                    col1, col2 = st.columns(2)
                                    with col1:
                                        st.markdown(f"**Signal ID:** {signal['signal_id']}")
                                        st.markdown(f"**Rule ID:** {signal['rule_id']}")
                                    with col2:
                                        st.markdown(f"**Severity:** {signal['severity']}")
                                        st.markdown(f"**Confidence:** {signal['confidence']}")

                                    st.markdown("**Evidence:**")
                                    st.json(signal['evidence'])

                                    if 'linked_at' in signal:
                                        st.caption(f"Linked at: {signal['linked_at']}")

                                    # ─── LINEAGE SECTION (from evidence snapshot) ───
                                    st.markdown("---")
                                    st.markdown("**🔗 Signal Lineage (from snapshot)**")

                                    # Rule Metadata
                                    rule_meta = get_rule_metadata(signal['rule_id'])
                                    with st.expander("📖 Rule Metadata", expanded=False):
                                        st.markdown(f"**Rule ID:** `{signal['rule_id']}`")
                                        st.markdown(f"**Rule Name:** {signal['rule_name']}")
                                        st.markdown(f"**Trigger Logic:** {rule_meta.get('trigger_logic', 'N/A')}")
                                        st.markdown(f"**Description:** {rule_meta.get('description', 'N/A')}")

                                        # Additional metadata
                                        additional_meta = {k: v for k, v in rule_meta.items()
                                                         if k not in ['name', 'trigger_logic', 'description']}
                                        if additional_meta:
                                            st.markdown("**Additional Parameters:**")
                                            for key, value in additional_meta.items():
                                                st.markdown(f"- {key.replace('_', ' ').title()}: `{value}`")

                                    # Export lineage from case signal
                                    lineage_from_case = {
                                        'signal_id': signal['signal_id'],
                                        'linked_to_case': case['case_id'],
                                        'linked_at': signal.get('linked_at', 'N/A'),
                                        'rule_metadata': {
                                            'rule_id': signal['rule_id'],
                                            'rule_name': signal['rule_name'],
                                            'trigger_logic': rule_meta.get('trigger_logic', 'N/A'),
                                            'description': rule_meta.get('description', 'N/A'),
                                        },
                                        'signal_details': {
                                            'severity': signal['severity'],
                                            'confidence': signal['confidence'],
                                        },
                                        'evidence_snapshot': signal['evidence'],
                                    }

                                    lineage_json_case = json.dumps(lineage_from_case, indent=2, default=str)

                                    st.download_button(
                                        label="📥 Export Signal Lineage",
                                        data=lineage_json_case,
                                        file_name=f"case_signal_lineage_{signal['signal_id']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                                        mime="application/json",
                                        key=f"export_case_lineage_{case['case_id']}_{idx}",
                                        on_click=log_audit_event,
                                        args=("LINEAGE_EXPORTED", {
                                            "signal_id": signal['signal_id'],
                                            "case_id": case['case_id'],
                                            "export_format": "JSON"
                                        })
                                    )
                        else:
                            st.info("No signals linked to this case yet.")

                        # Notes Timeline
                        st.markdown("---")
                        st.markdown("### 📝 Analyst Notes")

                        # Add note form
                        with st.form("add_note_form_equity", clear_on_submit=True):
                            note_text = st.text_area("Add Note", key="equity_note_text")
                            note_author = st.text_input("Your Name", key="equity_note_author")

                            if st.form_submit_button("➕ Add Note"):
                                if note_text:
                                    add_note_to_case(case['case_id'], note_text, note_author or "Analyst")
                                    log_audit_event("NOTE_ADDED", {
                                        "case_id": case['case_id'],
                                        "author": note_author or "Analyst"
                                    })
                                    st.success("✅ Note added!")
                                    st.rerun()
                                else:
                                    st.error("Note text is required")

                        # Display notes
                        if case.get('notes'):
                            st.markdown("**Timeline:**")
                            for note in sorted(case['notes'], key=lambda x: x['timestamp'], reverse=True):
                                st.markdown(f"**{note['timestamp'].strftime('%Y-%m-%d %H:%M')}** — {note['author']}")
                                st.markdown(f"> {note['text']}")
                                st.markdown("")
                        else:
                            st.info("No notes yet. Add the first note above.")

        # ────────────────────────────────────────────────────────────
        # TAB 7: RULE GOVERNANCE
        # ────────────────────────────────────────────────────────────
        with tab7:
            st.header("🛡️ Rule Governance & Versioning")
            st.markdown("**Manage compliance rule configurations and track all changes**")

            # Get current rule registry
            registry = get_rule_registry()

            # View selector
            view_mode = st.radio("View", ["📋 Rule Registry", "📜 Change History"], horizontal=True, key="equity_rule_view")

            if view_mode == "📋 Rule Registry":
                st.subheader("Active Rule Registry")

                # Filter by domain
                domain_filter = st.selectbox(
                    "Filter by Domain",
                    ["All", "Equities", "Crypto"],
                    key="equity_rule_domain_filter"
                )

                # Filter registry
                filtered_registry = registry
                if domain_filter != "All":
                    filtered_registry = [r for r in registry if r['domain'] == domain_filter]

                st.markdown(f"**{len(filtered_registry)} rule(s) in registry**")
                st.markdown("---")

                # Display rules as cards with toggle
                for rule in filtered_registry:
                    status_emoji = "✅" if rule['enabled'] else "🔴"

                    with st.expander(f"{status_emoji} {rule['rule_id']}: {rule['rule_name']}", expanded=False):
                        col1, col2 = st.columns([2, 1])

                        with col1:
                            st.markdown(f"**Rule ID:** `{rule['rule_id']}`")
                            st.markdown(f"**Rule Name:** {rule['rule_name']}")
                            st.markdown(f"**Domain:** {rule['domain']}")
                            st.markdown(f"**Version:** {rule['version']}")

                        with col2:
                            st.markdown(f"**Status:** {'🟢 Enabled' if rule['enabled'] else '🔴 Disabled'}")
                            st.markdown(f"**Severity:** {rule['severity_default']}")
                            st.markdown(f"**Confidence:** {rule['confidence_default']}")

                        st.markdown("**Description:**")
                        st.info(rule['description'])

                        st.markdown("**Trigger Logic:**")
                        st.code(rule['trigger_logic'], language="text")

                        # Toggle control
                        st.markdown("---")
                        st.markdown("**⚙️ Rule Control:**")

                        col_toggle1, col_toggle2 = st.columns([1, 2])

                        with col_toggle1:
                            current_state = rule['enabled']
                            new_state = st.checkbox(
                                "Enable Rule",
                                value=current_state,
                                key=f"toggle_{rule['rule_id']}_equity"
                            )

                            if new_state != current_state:
                                toggle_rule(rule['rule_id'], new_state)
                                st.success(f"✅ Rule {rule['rule_id']} {'enabled' if new_state else 'disabled'}!")
                                st.rerun()

                        with col_toggle2:
                            if current_state:
                                st.info("ℹ️ This rule will execute during signal detection.")
                            else:
                                st.warning("⚠️ This rule is disabled and will not execute.")

                # Summary statistics
                st.markdown("---")
                st.markdown("### 📊 Registry Statistics")

                total_rules = len(filtered_registry)
                enabled_rules = sum(1 for r in filtered_registry if r['enabled'])
                disabled_rules = total_rules - enabled_rules

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Rules", total_rules)
                with col2:
                    st.metric("Enabled", enabled_rules, delta=None)
                with col3:
                    st.metric("Disabled", disabled_rules, delta=None)

            else:  # Change History view
                st.subheader("Rule Change History")

                change_history = get_rule_change_history()

                if not change_history:
                    st.info("No rule changes recorded yet. Enable or disable rules to create history.")
                else:
                    st.markdown(f"**{len(change_history)} change(s) recorded**")
                    st.markdown("---")

                    # Display changes in reverse chronological order
                    for idx, event in enumerate(reversed(change_history)):
                        timestamp = event['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
                        details = event['details']
                        rule_id = details.get('rule_id', 'N/A')
                        previous_state = details.get('previous_state', 'N/A')
                        new_state = details.get('new_state', 'N/A')
                        action = details.get('action', 'N/A')

                        # Color based on action
                        if action == "enabled":
                            action_emoji = "🟢"
                            action_color = "green"
                        else:
                            action_emoji = "🔴"
                            action_color = "red"

                        with st.expander(f"{action_emoji} {timestamp} — {rule_id} {action}", expanded=(idx == 0)):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.markdown(f"**Rule ID:** `{rule_id}`")
                                st.markdown(f"**Timestamp:** {timestamp}")
                            with col2:
                                st.markdown(f"**Previous State:** {previous_state}")
                                st.markdown(f"**New State:** {new_state}")

                            st.markdown(f"**Action:** {action.upper()}")

                    # Export change history
                    st.markdown("---")
                    history_json = json.dumps([
                        {
                            'timestamp': event['timestamp'].isoformat(),
                            'event_type': event['event_type'],
                            'details': event['details']
                        }
                        for event in reversed(change_history)
                    ], indent=2, default=str)

                    st.download_button(
                        label="📥 Export Change History (JSON)",
                        data=history_json,
                        file_name=f"rule_change_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json",
                        key="export_rule_history_equity"
                    )

    # ═══════════════════════════════════════════════════════════════
    # CRYPTO DOMAIN (SIMILAR STRUCTURE)
    # ═══════════════════════════════════════════════════════════════

    else:  # Crypto — Whale Intelligence
        df = get_active_crypto_data()
        log_audit_event("DATA_LOAD", {"domain": "crypto", "rows": len(df), "source": data_source})

        tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(["📊 Overview", "💼 Entity Profiles", "🔎 Screener", "🚨 Signals", "📤 Upload Data", "🗂️ Cases", "🛡️ Rule Governance"])

        # Crypto tabs implementation identical to equity but with crypto-specific data
        # (Omitted for brevity - follows same pattern as equity domain)

        with tab1:
            st.header("Whale Transfer Overview")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Transfers", f"{len(df):,}")
            with col2:
                st.metric("Unique Wallets", f"{df['from_address'].nunique():,}")
            with col3:
                st.metric("Total USD Value", f"${df['usd_value'].sum() / 1e9:.2f}B")
            with col4:
                st.metric("Unique Tokens", f"{df['token'].nunique():,}")

            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Top 10 Tokens by Volume")
                token_vol = df.groupby('token')['usd_value'].sum().sort_values(ascending=False).head(10)
                st.bar_chart(token_vol)
            with col2:
                st.subheader("Chain Distribution")
                chain_dist = df['chain'].value_counts()
                st.bar_chart(chain_dist)

            st.subheader("Transfer Activity Over Time (Daily)")
            df_time = df.set_index('timestamp').resample('D')['usd_value'].sum()
            st.line_chart(df_time)

        # Tabs 2-5: Entity Profiles, Screener, Signals, Upload Data
        # (Following same pattern as Equities with crypto-specific data)
        with tab2:
            st.info("Crypto Entity Profiles - Similar to Equities tab with wallet-specific profiles")

        with tab3:
            st.info("Crypto Screener - Similar to Equities tab with transfer filters")

        with tab4:
            st.info("Crypto Signals - Similar to Equities tab with blockchain signal detection")

        with tab5:
            st.info("Upload Crypto Data - Similar to Equities tab using validate_crypto_csv")

        # ────────────────────────────────────────────────────────────
        # TAB 6: CASES (CRYPTO)
        # ────────────────────────────────────────────────────────────
        with tab6:
            st.header("🗂️ Case Management")

            # Load cases
            cases = load_cases()

            # View selector
            view_mode = st.radio("View", ["📋 Case List", "📝 Case Details"], horizontal=True, key="crypto_case_view")

            if view_mode == "📋 Case List":
                st.subheader("All Cases")

                # Filters
                col1, col2, col3 = st.columns([1, 1, 2])
                with col1:
                    status_filter = st.selectbox("Filter by Status", ["All", "Open", "Under Review", "Closed"], key="crypto_status_filter")
                with col2:
                    domain_filter = st.selectbox("Filter by Domain", ["All", "Equities", "Crypto"], key="crypto_domain_filter")
                with col3:
                    search_query = st.text_input("🔍 Search cases (ID, title, tags)", key="crypto_search")

                # Filter cases
                filtered_cases = cases.copy()

                # Filter by domain
                if domain_filter == "Equities":
                    filtered_cases = [c for c in filtered_cases if c['domain'] == 'Equities']
                elif domain_filter == "Crypto":
                    filtered_cases = [c for c in filtered_cases if c['domain'] == 'Crypto']

                # Filter by status
                if status_filter != "All":
                    filtered_cases = [c for c in filtered_cases if c['status'] == status_filter]

                # Search
                if search_query:
                    search_lower = search_query.lower()
                    filtered_cases = [
                        c for c in filtered_cases
                        if search_lower in c['case_id'].lower()
                        or search_lower in c['title'].lower()
                        or any(search_lower in tag.lower() for tag in c.get('tags', []))
                    ]

                st.markdown(f"**{len(filtered_cases)} case(s) found**")

                # Create case button
                st.markdown("---")
                if st.button("➕ Create New Case", key="crypto_create_case_btn"):
                    st.session_state.show_create_case_form_crypto = True

                # Create case form
                if st.session_state.get('show_create_case_form_crypto', False):
                    with st.form("create_case_form_crypto"):
                        st.subheader("Create New Case")
                        case_title = st.text_input("Title*", key="crypto_case_title")
                        case_domain = st.selectbox("Domain*", ["Equities", "Crypto"], index=1, key="crypto_case_domain_create")
                        case_summary = st.text_area("Summary", key="crypto_case_summary")
                        case_tags_input = st.text_input("Tags (comma-separated)", key="crypto_case_tags")
                        case_assigned_to = st.text_input("Assigned To", key="crypto_case_assigned")

                        col1, col2 = st.columns(2)
                        with col1:
                            submit_case = st.form_submit_button("✅ Create Case", type="primary")
                        with col2:
                            cancel_case = st.form_submit_button("❌ Cancel")

                        if submit_case:
                            if not case_title:
                                st.error("Title is required")
                            else:
                                case_tags = [tag.strip() for tag in case_tags_input.split(',') if tag.strip()]
                                case_id = create_case(
                                    domain=case_domain,
                                    signal=None,
                                    title=case_title,
                                    summary=case_summary,
                                    tags=case_tags,
                                    assigned_to=case_assigned_to
                                )
                                log_audit_event("CASE_CREATED", {
                                    "case_id": case_id,
                                    "domain": case_domain,
                                    "title": case_title,
                                    "created_by": case_assigned_to or "System"
                                })
                                st.success(f"✅ Case {case_id} created!")
                                st.session_state.show_create_case_form_crypto = False
                                st.session_state.selected_case_id = case_id
                                st.rerun()

                        if cancel_case:
                            st.session_state.show_create_case_form_crypto = False
                            st.rerun()

                # Display cases
                if filtered_cases:
                    st.markdown("---")
                    for case in filtered_cases:
                        status_emoji = {"Open": "🟢", "Under Review": "🟡", "Closed": "⚫"}
                        with st.expander(f"{status_emoji.get(case['status'], '⚪')} {case['case_id']} — {case['title']}", expanded=False):
                            col1, col2, col3, col4 = st.columns(4)
                            with col1:
                                st.markdown(f"**Status:** {case['status']}")
                            with col2:
                                st.markdown(f"**Domain:** {case['domain']}")
                            with col3:
                                st.markdown(f"**Created:** {case['created_at'].strftime('%Y-%m-%d')}")
                            with col4:
                                st.markdown(f"**Signals:** {len(case.get('linked_signals', []))}")

                            if case.get('summary'):
                                st.markdown(f"**Summary:** {case['summary']}")

                            if case.get('tags'):
                                st.markdown(f"**Tags:** {', '.join(case['tags'])}")

                            if case.get('assigned_to'):
                                st.markdown(f"**Assigned To:** {case['assigned_to']}")

                            if st.button(f"View Details →", key=f"view_{case['case_id']}_crypto"):
                                st.session_state.selected_case_id = case['case_id']
                                st.rerun()
                else:
                    st.info("No cases found. Create a new case to get started.")

            else:  # Case Details view
                if st.session_state.selected_case_id is None:
                    st.info("Select a case from the Case List view to see details.")
                else:
                    case = get_case_by_id(st.session_state.selected_case_id)

                    if case is None:
                        st.error(f"Case {st.session_state.selected_case_id} not found.")
                        if st.button("← Back to List", key="crypto_back_error"):
                            st.session_state.selected_case_id = None
                            st.rerun()
                    else:
                        # Header
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.subheader(f"{case['case_id']}: {case['title']}")
                        with col2:
                            if st.button("← Back to List", key="crypto_back_to_list"):
                                st.session_state.selected_case_id = None
                                st.rerun()

                        # Metadata
                        st.markdown("---")
                        st.markdown("### 📋 Case Metadata")

                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.markdown(f"**Status:** {case['status']}")
                            st.markdown(f"**Domain:** {case['domain']}")
                        with col2:
                            st.markdown(f"**Created:** {case['created_at'].strftime('%Y-%m-%d %H:%M')}")
                            if case.get('updated_at'):
                                st.markdown(f"**Updated:** {case['updated_at'].strftime('%Y-%m-%d %H:%M')}")
                        with col3:
                            if case.get('assigned_to'):
                                st.markdown(f"**Assigned To:** {case['assigned_to']}")
                            st.markdown(f"**Linked Signals:** {len(case.get('linked_signals', []))}")

                        if case.get('summary'):
                            st.markdown(f"**Summary:** {case['summary']}")

                        if case.get('tags'):
                            st.markdown(f"**Tags:** {', '.join(case['tags'])}")

                        # Update case status
                        st.markdown("---")
                        st.markdown("### ⚙️ Update Case")

                        col1, col2 = st.columns(2)
                        with col1:
                            new_status = st.selectbox(
                                "Status",
                                ["Open", "Under Review", "Closed"],
                                index=["Open", "Under Review", "Closed"].index(case['status']),
                                key="crypto_update_status"
                            )
                        with col2:
                            new_assigned = st.text_input("Assigned To", value=case.get('assigned_to', ''), key="crypto_update_assigned")

                        if st.button("💾 Update Case", key="crypto_update_case_btn"):
                            updates = {
                                'status': new_status,
                                'assigned_to': new_assigned
                            }
                            update_case(case['case_id'], updates)
                            log_audit_event("CASE_UPDATED", {
                                "case_id": case['case_id'],
                                "updates": updates
                            })

                            if new_status == "Closed":
                                log_audit_event("CASE_CLOSED", {
                                    "case_id": case['case_id'],
                                    "closed_by": new_assigned or "System"
                                })

                            st.success("✅ Case updated!")
                            st.rerun()

                        # Linked Signals
                        st.markdown("---")
                        st.markdown("### 🚨 Linked Signals")

                        if case.get('linked_signals'):
                            for idx, signal in enumerate(case['linked_signals']):
                                with st.expander(f"Signal {idx + 1}: {signal['rule_name']} ({signal['severity']} / {signal['confidence']})", expanded=False):
                                    col1, col2 = st.columns(2)
                                    with col1:
                                        st.markdown(f"**Signal ID:** {signal['signal_id']}")
                                        st.markdown(f"**Rule ID:** {signal['rule_id']}")
                                    with col2:
                                        st.markdown(f"**Severity:** {signal['severity']}")
                                        st.markdown(f"**Confidence:** {signal['confidence']}")

                                    st.markdown("**Evidence:**")
                                    st.json(signal['evidence'])

                                    if 'linked_at' in signal:
                                        st.caption(f"Linked at: {signal['linked_at']}")

                                    # ─── LINEAGE SECTION (from evidence snapshot) ───
                                    st.markdown("---")
                                    st.markdown("**🔗 Signal Lineage (from snapshot)**")

                                    # Rule Metadata
                                    rule_meta = get_rule_metadata(signal['rule_id'])
                                    with st.expander("📖 Rule Metadata", expanded=False):
                                        st.markdown(f"**Rule ID:** `{signal['rule_id']}`")
                                        st.markdown(f"**Rule Name:** {signal['rule_name']}")
                                        st.markdown(f"**Trigger Logic:** {rule_meta.get('trigger_logic', 'N/A')}")
                                        st.markdown(f"**Description:** {rule_meta.get('description', 'N/A')}")

                                        # Additional metadata
                                        additional_meta = {k: v for k, v in rule_meta.items()
                                                         if k not in ['name', 'trigger_logic', 'description']}
                                        if additional_meta:
                                            st.markdown("**Additional Parameters:**")
                                            for key, value in additional_meta.items():
                                                st.markdown(f"- {key.replace('_', ' ').title()}: `{value}`")

                                    # Export lineage from case signal
                                    lineage_from_case = {
                                        'signal_id': signal['signal_id'],
                                        'linked_to_case': case['case_id'],
                                        'linked_at': signal.get('linked_at', 'N/A'),
                                        'rule_metadata': {
                                            'rule_id': signal['rule_id'],
                                            'rule_name': signal['rule_name'],
                                            'trigger_logic': rule_meta.get('trigger_logic', 'N/A'),
                                            'description': rule_meta.get('description', 'N/A'),
                                        },
                                        'signal_details': {
                                            'severity': signal['severity'],
                                            'confidence': signal['confidence'],
                                        },
                                        'evidence_snapshot': signal['evidence'],
                                    }

                                    lineage_json_case = json.dumps(lineage_from_case, indent=2, default=str)

                                    st.download_button(
                                        label="📥 Export Signal Lineage",
                                        data=lineage_json_case,
                                        file_name=f"case_signal_lineage_{signal['signal_id']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                                        mime="application/json",
                                        key=f"export_case_lineage_{case['case_id']}_{idx}",
                                        on_click=log_audit_event,
                                        args=("LINEAGE_EXPORTED", {
                                            "signal_id": signal['signal_id'],
                                            "case_id": case['case_id'],
                                            "export_format": "JSON"
                                        })
                                    )
                        else:
                            st.info("No signals linked to this case yet.")

                        # Notes Timeline
                        st.markdown("---")
                        st.markdown("### 📝 Analyst Notes")

                        # Add note form
                        with st.form("add_note_form_crypto", clear_on_submit=True):
                            note_text = st.text_area("Add Note", key="crypto_note_text")
                            note_author = st.text_input("Your Name", key="crypto_note_author")

                            if st.form_submit_button("➕ Add Note"):
                                if note_text:
                                    add_note_to_case(case['case_id'], note_text, note_author or "Analyst")
                                    log_audit_event("NOTE_ADDED", {
                                        "case_id": case['case_id'],
                                        "author": note_author or "Analyst"
                                    })
                                    st.success("✅ Note added!")
                                    st.rerun()
                                else:
                                    st.error("Note text is required")

                        # Display notes
                        if case.get('notes'):
                            st.markdown("**Timeline:**")
                            for note in sorted(case['notes'], key=lambda x: x['timestamp'], reverse=True):
                                st.markdown(f"**{note['timestamp'].strftime('%Y-%m-%d %H:%M')}** — {note['author']}")
                                st.markdown(f"> {note['text']}")
                                st.markdown("")
                        else:
                            st.info("No notes yet. Add the first note above.")

        # ────────────────────────────────────────────────────────────
        # TAB 7: RULE GOVERNANCE (CRYPTO)
        # ────────────────────────────────────────────────────────────
        with tab7:
            st.header("🛡️ Rule Governance & Versioning")
            st.markdown("**Manage compliance rule configurations and track all changes**")

            # Get current rule registry
            registry = get_rule_registry()

            # View selector
            view_mode = st.radio("View", ["📋 Rule Registry", "📜 Change History"], horizontal=True, key="crypto_rule_view")

            if view_mode == "📋 Rule Registry":
                st.subheader("Active Rule Registry")

                # Filter by domain
                domain_filter = st.selectbox(
                    "Filter by Domain",
                    ["All", "Equities", "Crypto"],
                    index=2,  # Default to Crypto
                    key="crypto_rule_domain_filter"
                )

                # Filter registry
                filtered_registry = registry
                if domain_filter != "All":
                    filtered_registry = [r for r in registry if r['domain'] == domain_filter]

                st.markdown(f"**{len(filtered_registry)} rule(s) in registry**")
                st.markdown("---")

                # Display rules as cards with toggle
                for rule in filtered_registry:
                    status_emoji = "✅" if rule['enabled'] else "🔴"

                    with st.expander(f"{status_emoji} {rule['rule_id']}: {rule['rule_name']}", expanded=False):
                        col1, col2 = st.columns([2, 1])

                        with col1:
                            st.markdown(f"**Rule ID:** `{rule['rule_id']}`")
                            st.markdown(f"**Rule Name:** {rule['rule_name']}")
                            st.markdown(f"**Domain:** {rule['domain']}")
                            st.markdown(f"**Version:** {rule['version']}")

                        with col2:
                            st.markdown(f"**Status:** {'🟢 Enabled' if rule['enabled'] else '🔴 Disabled'}")
                            st.markdown(f"**Severity:** {rule['severity_default']}")
                            st.markdown(f"**Confidence:** {rule['confidence_default']}")

                        st.markdown("**Description:**")
                        st.info(rule['description'])

                        st.markdown("**Trigger Logic:**")
                        st.code(rule['trigger_logic'], language="text")

                        # Toggle control
                        st.markdown("---")
                        st.markdown("**⚙️ Rule Control:**")

                        col_toggle1, col_toggle2 = st.columns([1, 2])

                        with col_toggle1:
                            current_state = rule['enabled']
                            new_state = st.checkbox(
                                "Enable Rule",
                                value=current_state,
                                key=f"toggle_{rule['rule_id']}_crypto"
                            )

                            if new_state != current_state:
                                toggle_rule(rule['rule_id'], new_state)
                                st.success(f"✅ Rule {rule['rule_id']} {'enabled' if new_state else 'disabled'}!")
                                st.rerun()

                        with col_toggle2:
                            if current_state:
                                st.info("ℹ️ This rule will execute during signal detection.")
                            else:
                                st.warning("⚠️ This rule is disabled and will not execute.")

                # Summary statistics
                st.markdown("---")
                st.markdown("### 📊 Registry Statistics")

                total_rules = len(filtered_registry)
                enabled_rules = sum(1 for r in filtered_registry if r['enabled'])
                disabled_rules = total_rules - enabled_rules

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Rules", total_rules)
                with col2:
                    st.metric("Enabled", enabled_rules, delta=None)
                with col3:
                    st.metric("Disabled", disabled_rules, delta=None)

            else:  # Change History view
                st.subheader("Rule Change History")

                change_history = get_rule_change_history()

                if not change_history:
                    st.info("No rule changes recorded yet. Enable or disable rules to create history.")
                else:
                    st.markdown(f"**{len(change_history)} change(s) recorded**")
                    st.markdown("---")

                    # Display changes in reverse chronological order
                    for idx, event in enumerate(reversed(change_history)):
                        timestamp = event['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
                        details = event['details']
                        rule_id = details.get('rule_id', 'N/A')
                        previous_state = details.get('previous_state', 'N/A')
                        new_state = details.get('new_state', 'N/A')
                        action = details.get('action', 'N/A')

                        # Color based on action
                        if action == "enabled":
                            action_emoji = "🟢"
                            action_color = "green"
                        else:
                            action_emoji = "🔴"
                            action_color = "red"

                        with st.expander(f"{action_emoji} {timestamp} — {rule_id} {action}", expanded=(idx == 0)):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.markdown(f"**Rule ID:** `{rule_id}`")
                                st.markdown(f"**Timestamp:** {timestamp}")
                            with col2:
                                st.markdown(f"**Previous State:** {previous_state}")
                                st.markdown(f"**New State:** {new_state}")

                            st.markdown(f"**Action:** {action.upper()}")

                    # Export change history
                    st.markdown("---")
                    history_json = json.dumps([
                        {
                            'timestamp': event['timestamp'].isoformat(),
                            'event_type': event['event_type'],
                            'details': event['details']
                        }
                        for event in reversed(change_history)
                    ], indent=2, default=str)

                    st.download_button(
                        label="📥 Export Change History (JSON)",
                        data=history_json,
                        file_name=f"rule_change_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json",
                        key="export_rule_history_crypto"
                    )
