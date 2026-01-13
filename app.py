# app.py

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

st.set_page_config(
    page_title="Compliance Intelligence Platform",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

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
    """Run all equity signal detection rules."""
    all_signals = []
    
    all_signals.extend(detect_high_value_outlier_equity(df))
    all_signals.extend(detect_repeat_insider(df))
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
    """Run all crypto signal detection rules."""
    all_signals = []
    
    all_signals.extend(detect_high_value_outlier_crypto(df))
    all_signals.extend(detect_exchange_flow(df))
    all_signals.extend(detect_dormant_wake(df))
    
    signals_df = pd.DataFrame(all_signals)
    if len(signals_df) > 0:
        signals_df = signals_df.drop_duplicates(subset=['signal_id'])
    
    return signals_df

# ═══════════════════════════════════════════════════════════════
# SESSION STATE INITIALIZATION
# ═══════════════════════════════════════════════════════════════

if 'audit_log' not in st.session_state:
    st.session_state.audit_log = []

def log_audit_event(event_type, details):
    """Add event to audit log."""
    st.session_state.audit_log.append({
        'timestamp': datetime.now(),
        'event_type': event_type,
        'details': details
    })

# ═══════════════════════════════════════════════════════════════
# UI — HEADER
# ═══════════════════════════════════════════════════════════════

st.title("🔍 Explainable Market & On-Chain Compliance Intelligence Platform")
st.markdown("""
**Rule-based, human-in-the-loop compliance surveillance**  
Educational demonstration only • No trading advice • No predictions • Explainability-first
""")

# ═══════════════════════════════════════════════════════════════
# UI — SIDEBAR
# ═══════════════════════════════════════════════════════════════

st.sidebar.title("Navigation")

domain = st.sidebar.radio(
    "Select Domain",
    ["Equities — Insider Intelligence", "Crypto — Whale Intelligence"],
    key="domain_selector"
)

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
# UI — EQUITIES DOMAIN
# ═══════════════════════════════════════════════════════════════

if domain == "Equities — Insider Intelligence":
    df = load_insider_data()
    log_audit_event("DATA_LOAD", {"domain": "equities", "rows": len(df)})
    
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "👤 Entity Profiles", "🔎 Screener", "🚨 Signals"])
    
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

# ═══════════════════════════════════════════════════════════════
# UI — CRYPTO DOMAIN
# ═══════════════════════════════════════════════════════════════

else:  # Crypto — Whale Intelligence
    df = load_crypto_data()
    log_audit_event("DATA_LOAD", {"domain": "crypto", "rows": len(df)})
    
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "💼 Entity Profiles", "🔎 Screener", "🚨 Signals"])
    
    # ────────────────────────────────────────────────────────────
    # TAB 1: OVERVIEW
    # ────────────────────────────────────────────────────────────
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
    
    # ────────────────────────────────────────────────────────────
    # TAB 2: ENTITY PROFILES
    # ────────────────────────────────────────────────────────────
    with tab2:
        st.header("Entity Profiles")
        
        profile_type = st.radio("Profile Type", ["By Wallet", "By Token"], horizontal=True)
        
        if profile_type == "By Wallet":
            wallet_options = df['from_address'].unique()[:100]  # Limit for performance
            selected_wallet = st.selectbox("Select Wallet (showing first 100)", wallet_options)
            
            wallet_data = df[df['from_address'] == selected_wallet].copy()
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Transfers", len(wallet_data))
            with col2:
                st.metric("Total USD Value", f"${wallet_data['usd_value'].sum():,.0f}")
            with col3:
                st.metric("Avg Transfer Size", f"${wallet_data['usd_value'].mean():,.0f}")
            with col4:
                st.metric("Tokens Used", wallet_data['token'].nunique())
            
            st.subheader("Transfer History")
            st.dataframe(
                wallet_data[['timestamp', 'to_address', 'token', 'amount', 'usd_value', 'chain']].sort_values('timestamp', ascending=False),
                use_container_width=True,
                height=400
            )
        
        else:  # By Token
            selected_token = st.selectbox("Select Token", sorted(df['token'].unique()))
            
            token_data = df[df['token'] == selected_token].copy()
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Transfers", len(token_data))
            with col2:
                st.metric("Unique Wallets", token_data['from_address'].nunique())
            with col3:
                st.metric("Total USD Value", f"${token_data['usd_value'].sum():,.0f}")
            with col4:
                st.metric("Avg Transfer Size", f"${token_data['usd_value'].mean():,.0f}")
            
            st.subheader("Transfer Activity")
            st.dataframe(
                token_data[['timestamp', 'from_address', 'to_address', 'amount', 'usd_value', 'chain']].sort_values('timestamp', ascending=False),
                use_container_width=True,
                height=400
            )
    
    # ────────────────────────────────────────────────────────────
    # TAB 3: SCREENER
    # ────────────────────────────────────────────────────────────
    with tab3:
        st.header("Whale Transfer Screener")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            token_filter = st.multiselect("Token", options=sorted(df['token'].unique()))
        with col2:
            chain_filter = st.multiselect("Chain", options=sorted(df['chain'].unique()))
        with col3:
            entity_type_filter = st.multiselect("Entity Type", options=['whale', 'exchange', 'unknown'])
        with col4:
            min_value = st.number_input("Min USD Value ($)", min_value=0, value=0, step=100000)
        
        date_range = st.date_input(
            "Date Range",
            value=(df['timestamp'].min().date(), df['timestamp'].max().date()),
            key="crypto_date_range"
        )
        
        filtered = df.copy()
        
        if token_filter:
            filtered = filtered[filtered['token'].isin(token_filter)]
        if chain_filter:
            filtered = filtered[filtered['chain'].isin(chain_filter)]
        if entity_type_filter:
            filtered = filtered[
                (filtered['from_entity_type'].isin(entity_type_filter)) |
                (filtered['to_entity_type'].isin(entity_type_filter))
            ]
        if min_value > 0:
            filtered = filtered[filtered['usd_value'] >= min_value]
        if len(date_range) == 2:
            filtered = filtered[
                (filtered['timestamp'].dt.date >= date_range[0]) &
                (filtered['timestamp'].dt.date <= date_range[1])
            ]
        
        st.markdown(f"**{len(filtered):,} transfers match filters**")
        
        log_audit_event("SCREENER_FILTER", {
            "domain": "crypto",
            "filters": {
                "tokens": token_filter,
                "chains": chain_filter,
                "entity_types": entity_type_filter,
                "min_value": min_value
            },
            "results": len(filtered)
        })
        
        display_cols = [
            'timestamp', 'chain', 'from_entity_name', 'to_entity_name',
            'token', 'amount', 'usd_value', 'from_entity_type', 'to_entity_type'
        ]
        
        display_df = filtered[display_cols].copy()
        display_df['from_entity_name'] = display_df['from_entity_name'].fillna('Unknown')
        display_df['to_entity_name'] = display_df['to_entity_name'].fillna('Unknown')
        
        st.dataframe(
            display_df.sort_values('timestamp', ascending=False),
            use_container_width=True,
            height=400
        )
        
        csv = filtered.to_csv(index=False)
        st.download_button(
            label="📥 Download Filtered Results (CSV)",
            data=csv,
            file_name=f"whale_transfers_filtered_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    # ────────────────────────────────────────────────────────────
    # TAB 4: SIGNALS
    # ────────────────────────────────────────────────────────────
    with tab4:
        st.header("Compliance Signals — Whale Activity")
        
        with st.spinner("Running signal detection rules..."):
            signals = detect_all_crypto_signals(df)
        
        log_audit_event("SIGNAL_DETECTION", {
            "domain": "crypto",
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
                    key="crypto_signal_type"
                )
            with col2:
                severity_filter = st.multiselect(
                    "Filter by Severity",
                    options=['HIGH', 'MEDIUM', 'LOW'],
                    default=['HIGH', 'MEDIUM', 'LOW'],
                    key="crypto_severity"
                )
            with col3:
                confidence_filter = st.multiselect(
                    "Filter by Confidence",
                    options=['HIGH', 'MEDIUM', 'LOW'],
                    default=['HIGH', 'MEDIUM', 'LOW'],
                    key="crypto_confidence"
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
                    f"{signal['token']} on {signal['chain']} — "
                    f"{signal['transaction_date'].strftime('%Y-%m-%d %H:%M')}",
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
                    
                    if st.button(f"Log Review for {signal['signal_id']}", key=f"log_{signal['signal_id']}"):
                        log_audit_event("SIGNAL_REVIEWED", {
                            "signal_id": signal['signal_id'],
                            "rule_id": signal['rule_id'],
                            "from_entity": signal['from_entity'],
                            "to_entity": signal['to_entity']
                        })
                        st.success(f"✅ Review logged for {signal['signal_id']}")
            
            st.markdown("---")
            signals_csv = filtered_signals.to_csv(index=False)
            st.download_button(
                label="📥 Download All Signals (CSV)",
                data=signals_csv,
                file_name=f"crypto_signals_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
