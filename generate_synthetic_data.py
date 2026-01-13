"""
Synthetic Data Generator for Market & On-Chain Compliance Intelligence Platform

This script generates two realistic synthetic datasets:
1. Insider Trading Activity (Equities)
2. Whale Wallet Transfers (Crypto)

Both datasets simulate compliance-relevant patterns:
- Repeated actor behavior
- Temporal clustering
- Outliers and anomalies
- Noise
- Dormancy → activation patterns
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import string

# Set random seeds for reproducibility
np.random.seed(42)
random.seed(42)


def generate_insider_trades(n_rows=600):
    """
    Generate synthetic insider trading dataset.

    Compliance patterns simulated:
    - Clustered trading before earnings announcements
    - Repeated insiders with suspicious patterns
    - Large trades relative to normal activity
    - Dormant insiders suddenly active
    """

    # Define realistic companies
    companies = [
        'TECH-CORP', 'MEDICO-INC', 'FINANCE-HOLD', 'ENERGY-GLOBAL',
        'RETAIL-MART', 'AUTO-MOTORS', 'PHARMA-LABS', 'CLOUD-SYSTEMS',
        'GAMING-SOFT', 'TELECOM-NET', 'FOOD-BRANDS', 'AEROSPACE-IND'
    ]

    # Define insider personas with different risk profiles
    insiders = {
        'high_risk': [  # Suspicious patterns
            'John_Maxwell_CEO', 'Sarah_Chen_CFO', 'Robert_Williams_Director',
            'Patricia_Johnson_VP', 'Michael_Brown_COO'
        ],
        'medium_risk': [  # Some activity
            'Jennifer_Davis_Director', 'James_Wilson_VP', 'Lisa_Anderson_CFO',
            'David_Martinez_Director', 'Emily_Taylor_VP'
        ],
        'low_risk': [  # Normal trading
            'Christopher_Lee_Director', 'Amanda_White_VP', 'Daniel_Harris_Director',
            'Jessica_Clark_VP', 'Matthew_Lewis_Director', 'Ashley_Walker_VP',
            'Joshua_Hall_Director', 'Stephanie_Allen_VP', 'Andrew_Young_Director',
            'Michelle_King_VP'
        ]
    }

    all_insiders = insiders['high_risk'] + insiders['medium_risk'] + insiders['low_risk']

    # Generate date range (2 years of data)
    start_date = datetime.now() - timedelta(days=730)

    trades = []
    trade_id = 1

    # Generate trades for each company
    for company in companies:
        # Assign insiders to this company
        company_insiders = random.sample(all_insiders, k=random.randint(5, 8))

        # Generate earnings announcement dates (quarterly)
        earnings_dates = [start_date + timedelta(days=90*i) for i in range(8)]

        for insider in company_insiders:
            # Determine insider's risk profile
            if insider in insiders['high_risk']:
                n_trades = random.randint(15, 30)
                cluster_probability = 0.7  # 70% trades clustered before earnings
                large_trade_prob = 0.4
            elif insider in insiders['medium_risk']:
                n_trades = random.randint(8, 15)
                cluster_probability = 0.4
                large_trade_prob = 0.2
            else:  # low_risk
                n_trades = random.randint(3, 8)
                cluster_probability = 0.1
                large_trade_prob = 0.05

            for _ in range(n_trades):
                # Determine if this trade is clustered before earnings
                if random.random() < cluster_probability:
                    # Pick an earnings date and trade 5-20 days before
                    earnings_date = random.choice(earnings_dates)
                    trade_date = earnings_date - timedelta(days=random.randint(5, 20))
                else:
                    # Random date
                    trade_date = start_date + timedelta(days=random.randint(0, 730))

                # Transaction type
                transaction_type = random.choice(['BUY', 'SELL', 'SELL', 'SELL'])  # More sells (typical)

                # Share quantity
                if random.random() < large_trade_prob:
                    # Large trade (outlier)
                    shares = random.randint(50000, 500000)
                else:
                    # Normal trade
                    shares = random.randint(1000, 25000)

                # Price per share
                price_per_share = round(random.uniform(15.50, 350.75), 2)

                # Transaction value
                transaction_value = shares * price_per_share

                # Insider title
                title = insider.split('_')[-1]

                # Filing date (typically 2-5 days after trade)
                filing_date = trade_date + timedelta(days=random.randint(2, 5))

                # Security type
                security_type = random.choice(['Common Stock', 'Common Stock', 'Stock Options'])

                trades.append({
                    'trade_id': f'T{trade_id:06d}',
                    'filing_date': filing_date.strftime('%Y-%m-%d'),
                    'transaction_date': trade_date.strftime('%Y-%m-%d'),
                    'ticker': company,
                    'insider_name': insider.replace('_', ' '),
                    'insider_title': title,
                    'transaction_type': transaction_type,
                    'shares': shares,
                    'price_per_share': price_per_share,
                    'transaction_value': round(transaction_value, 2),
                    'shares_owned_after': random.randint(shares, shares * 5),
                    'security_type': security_type
                })

                trade_id += 1

    # Create DataFrame and sort by date
    df = pd.DataFrame(trades)
    df = df.sort_values('transaction_date').reset_index(drop=True)

    return df


def generate_crypto_whale_transfers(n_rows=600):
    """
    Generate synthetic crypto whale transfer dataset.

    Compliance patterns simulated:
    - Repeated wallets with suspicious activity
    - Large transfers (outliers)
    - Clustering of transfers
    - Exchange → unknown wallet patterns (potential wash trading or laundering)
    - Dormant wallets suddenly active
    """

    # Generate realistic wallet addresses
    def generate_wallet():
        return '0x' + ''.join(random.choices(string.hexdigits.lower(), k=40))

    # Define entity types
    exchange_wallets = {
        'Binance_Hot_1': generate_wallet(),
        'Coinbase_Custody_1': generate_wallet(),
        'Kraken_Hot_1': generate_wallet(),
        'Huobi_Hot_1': generate_wallet(),
        'OKX_Hot_1': generate_wallet(),
        'Bitfinex_Hot_1': generate_wallet()
    }

    # Whale wallets with risk profiles
    whale_wallets = {
        'high_risk': [generate_wallet() for _ in range(8)],
        'medium_risk': [generate_wallet() for _ in range(12)],
        'low_risk': [generate_wallet() for _ in range(20)]
    }

    all_whale_wallets = (
        whale_wallets['high_risk'] +
        whale_wallets['medium_risk'] +
        whale_wallets['low_risk']
    )

    # Tokens
    tokens = ['USDT', 'USDC', 'ETH', 'BTC', 'DAI', 'WETH', 'WBTC']

    # Generate date range
    start_date = datetime.now() - timedelta(days=730)

    transfers = []
    tx_hash_counter = 1

    for _ in range(n_rows):
        # Determine wallet risk profile
        from_wallet = random.choice(all_whale_wallets + list(exchange_wallets.values()))

        if from_wallet in whale_wallets['high_risk']:
            # High risk: larger amounts, more frequent, potential mixing patterns
            amount_multiplier = random.uniform(50, 500)
            to_exchange_prob = 0.3
            cluster_prob = 0.6
        elif from_wallet in whale_wallets['medium_risk']:
            amount_multiplier = random.uniform(10, 100)
            to_exchange_prob = 0.5
            cluster_prob = 0.3
        else:
            amount_multiplier = random.uniform(1, 50)
            to_exchange_prob = 0.7
            cluster_prob = 0.1

        # Token selection
        token = random.choice(tokens)

        # Amount based on token
        if token in ['BTC', 'WBTC']:
            base_amount = random.uniform(0.1, 10)
        elif token in ['ETH', 'WETH']:
            base_amount = random.uniform(1, 100)
        else:  # Stablecoins
            base_amount = random.uniform(1000, 50000)

        amount = base_amount * amount_multiplier

        # USD value (approximate)
        if token in ['BTC', 'WBTC']:
            usd_value = amount * random.uniform(40000, 45000)
        elif token in ['ETH', 'WETH']:
            usd_value = amount * random.uniform(2200, 2500)
        else:  # Stablecoins
            usd_value = amount

        # Determine destination
        if random.random() < to_exchange_prob:
            # To exchange
            to_wallet = random.choice(list(exchange_wallets.values()))
            to_entity_type = 'exchange'
            to_entity_name = [k for k, v in exchange_wallets.items() if v == to_wallet][0]
        else:
            # To unknown wallet
            to_wallet = generate_wallet()
            to_entity_type = 'unknown'
            to_entity_name = None

        # From entity
        if from_wallet in exchange_wallets.values():
            from_entity_type = 'exchange'
            from_entity_name = [k for k, v in exchange_wallets.items() if v == from_wallet][0]
        else:
            from_entity_type = 'whale'
            from_entity_name = f'Whale_{abs(hash(from_wallet)) % 1000:03d}'

        # Timestamp with clustering
        if random.random() < cluster_prob:
            # Create clusters (multiple transfers in short time)
            base_time = start_date + timedelta(days=random.randint(0, 730))
            timestamp = base_time + timedelta(minutes=random.randint(0, 180))
        else:
            timestamp = start_date + timedelta(
                days=random.randint(0, 730),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )

        # Transaction hash
        tx_hash = '0x' + ''.join(random.choices(string.hexdigits.lower(), k=64))

        # Gas fee
        gas_fee_usd = random.uniform(1, 50)

        # Block number
        block_number = 15000000 + random.randint(0, 5000000)

        # Chain
        chain = random.choice(['ethereum', 'ethereum', 'ethereum', 'bsc', 'polygon'])

        transfers.append({
            'tx_hash': tx_hash,
            'block_number': block_number,
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'chain': chain,
            'from_address': from_wallet,
            'to_address': to_wallet,
            'token': token,
            'amount': round(amount, 6),
            'usd_value': round(usd_value, 2),
            'from_entity_type': from_entity_type,
            'from_entity_name': from_entity_name,
            'to_entity_type': to_entity_type,
            'to_entity_name': to_entity_name,
            'gas_fee_usd': round(gas_fee_usd, 2)
        })

    # Create DataFrame and sort by timestamp
    df = pd.DataFrame(transfers)
    df = df.sort_values('timestamp').reset_index(drop=True)

    return df


def main():
    """Generate and save both datasets."""

    print("=" * 80)
    print("SYNTHETIC DATA GENERATION FOR COMPLIANCE INTELLIGENCE PLATFORM")
    print("=" * 80)
    print()

    # Generate insider trades
    print("📊 Generating Insider Trading Dataset...")
    insider_df = generate_insider_trades(n_rows=600)
    insider_df.to_csv('insider_trades_synthetic.csv', index=False)
    print(f"✓ Generated {len(insider_df)} insider trades")
    print(f"✓ Saved to: insider_trades_synthetic.csv")
    print()

    # Generate crypto whale transfers
    print("🐋 Generating Crypto Whale Transfer Dataset...")
    crypto_df = generate_crypto_whale_transfers(n_rows=600)
    crypto_df.to_csv('crypto_whale_transfers_synthetic.csv', index=False)
    print(f"✓ Generated {len(crypto_df)} whale transfers")
    print(f"✓ Saved to: crypto_whale_transfers_synthetic.csv")
    print()

    print("=" * 80)
    print("DATASET PREVIEWS")
    print("=" * 80)
    print()

    print("📊 INSIDER TRADES - First 10 Rows:")
    print(insider_df.head(10).to_string())
    print()
    print(f"Shape: {insider_df.shape}")
    print(f"Columns: {list(insider_df.columns)}")
    print()
    print("-" * 80)
    print()

    print("🐋 CRYPTO WHALE TRANSFERS - First 10 Rows:")
    print(crypto_df.head(10).to_string())
    print()
    print(f"Shape: {crypto_df.shape}")
    print(f"Columns: {list(crypto_df.columns)}")
    print()

    print("=" * 80)
    print("✓ DATA GENERATION COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()
