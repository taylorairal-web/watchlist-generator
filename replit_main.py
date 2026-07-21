"""
Watchlist Generator - Replit Backend
Deploy this on Replit to run the API server
"""

from flask import Flask, jsonify, render_template_string
import requests
import json
from datetime import datetime

app = Flask(__name__)

# TradingView Symbol Mappings
TRADINGVIEW_SYMBOLS = {
    'hyperliquid': {
        'BTC': 'BTCUSDT', 'ETH': 'ETHUSDT', 'DOGE': 'DOGEUSDT', 'ARB': 'ARBUSDT',
        'BLUR': 'BLURSDT', 'SUI': 'SUIUSDT', 'SOL': 'SOLUSDT', 'MATIC': 'MATICUSDT',
        'OP': 'OPUSDT', 'INJ': 'INJUSDT', 'JTO': 'JTOUSDT', 'UNI': 'UNIUSDT',
        'LINK': 'LINKUSDT', 'AVA': 'AVAUSDT', 'ADA': 'ADAUSDT', 'AVAX': 'AVAXUSDT'
    },
    'bitget': {
        'BTC': 'BTCUSDT', 'ETH': 'ETHUSDT', 'DOGE': 'DOGEUSDT', 'ARB': 'ARBUSDT',
        'SOL': 'SOLUSDT', 'OP': 'OPUSDT', 'BLUR': 'BLURDT', 'SUI': 'SUIUSDT',
        'MATIC': 'MATICUSDT', 'INJ': 'INJUSDT', 'JTO': 'JTOUSDT', 'UNI': 'UNIUSDT',
        'LINK': 'LINKUSDT', 'AVAX': 'AVAXUSDT', 'DOT': 'DOTUSDT', 'XRP': 'XRPUSDT',
        'ADA': 'ADAUSDT'
    },
    'kraken': {
        'BTC': 'BTCUSDT', 'ETH': 'ETHUSDT', 'DOGE': 'DOGEUSDT', 'ARB': 'ARBUSDT',
        'SOL': 'SOLUSDT', 'MATIC': 'MATICUSDT', 'OP': 'OPUSDT', 'INJ': 'INJUSDT',
        'LINK': 'LINKUSDT', 'AVAX': 'AVAXUSDT', 'DOT': 'DOTUSDT', 'XRP': 'XRPUSDT',
        'ADA': 'ADAUSDT'
    }
}

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'timestamp': datetime.utcnow().isoformat()})

@app.route('/api/hyperliquid')
def api_hyperliquid():
    """Fetch Hyperliquid perps"""
    try:
        response = requests.post(
            'https://api.hyperliquid.xyz/info',
            json={'type': 'meta'},
            timeout=30
        )
        response.raise_for_status()
        data = response.json()

        perps = []
        tv_symbols = TRADINGVIEW_SYMBOLS['hyperliquid']

        if isinstance(data, list):
            for coin in data:
                if 'name' not in coin:
                    continue
                symbol = coin['name'].replace('PERP', '').strip()
                if symbol in tv_symbols:
                    perps.append({
                        'symbol': symbol,
                        'name': symbol,
                        'tv_symbol': tv_symbols[symbol],
                        'on_tradingview': True
                    })

        return jsonify({
            'coins': len(perps),
            'perps': perps,
            'exchange': 'hyperliquid',
            'success': True,
            'updated': datetime.utcnow().isoformat() + 'Z'
        })
    except Exception as e:
        return jsonify({
            'error': f'Hyperliquid error: {str(e)}',
            'success': False,
            'exchange': 'hyperliquid',
            'coins': 0,
            'perps': []
        }), 500

@app.route('/api/bitget')
def api_bitget():
    """Fetch Bitget symbols"""
    try:
        response = requests.get(
            'https://api.bitget.com/spot/v1/market/symbols',
            timeout=30
        )
        response.raise_for_status()
        data = response.json()

        perps = []
        tv_symbols = TRADINGVIEW_SYMBOLS['bitget']
        seen = set()

        symbols_list = data.get('data', [])
        if isinstance(symbols_list, list):
            for pair in symbols_list:
                if 'symbolName' not in pair:
                    continue
                symbol = pair['symbolName'].split('_')[0]
                if symbol in tv_symbols and symbol not in seen:
                    seen.add(symbol)
                    perps.append({
                        'symbol': symbol,
                        'name': symbol,
                        'tv_symbol': tv_symbols[symbol],
                        'on_tradingview': True
                    })

        return jsonify({
            'coins': len(perps),
            'perps': perps,
            'exchange': 'bitget',
            'success': True,
            'updated': datetime.utcnow().isoformat() + 'Z'
        })
    except Exception as e:
        return jsonify({
            'error': f'Bitget error: {str(e)}',
            'success': False,
            'exchange': 'bitget',
            'coins': 0,
            'perps': []
        }), 500

@app.route('/api/kraken')
def api_kraken():
    """Fetch Kraken pairs"""
    try:
        response = requests.get(
            'https://api.kraken.com/0/public/Pairs',
            timeout=30
        )
        response.raise_for_status()
        data = response.json()

        perps = []
        tv_symbols = TRADINGVIEW_SYMBOLS['kraken']
        seen = set()

        result = data.get('result', {})
        if isinstance(result, dict):
            for symbol in result:
                if 'PF_' in symbol:
                    base = symbol.split('PF_')[1].split('USD')[0]
                    if base in tv_symbols and base not in seen:
                        seen.add(base)
                        perps.append({
                            'symbol': base,
                            'name': base,
                            'tv_symbol': tv_symbols[base],
                            'on_tradingview': True
                        })

        return jsonify({
            'coins': len(perps),
            'perps': perps,
            'exchange': 'kraken',
            'success': True,
            'updated': datetime.utcnow().isoformat() + 'Z'
        })
    except Exception as e:
        return jsonify({
            'error': f'Kraken error: {str(e)}',
            'success': False,
            'exchange': 'kraken',
            'coins': 0,
            'perps': []
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
