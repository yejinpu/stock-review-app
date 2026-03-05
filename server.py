#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票数据代理服务器
用于解决浏览器 CORS 限制，从新浪财经获取 A 股指数数据
同时提供静态文件服务
"""

import http.server
import socketserver
import urllib.request
import urllib.parse
import json
import re
import os
from datetime import datetime

PORT = 3000

MIME_TYPES = {
    '.html': 'text/html; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.js': 'application/javascript; charset=utf-8',
    '.json': 'application/json; charset=utf-8',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.gif': 'image/gif',
    '.svg': 'image/svg+xml',
    '.ico': 'image/x-icon'
}

class StockProxyHandler(http.server.BaseHTTPRequestHandler):
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        if self.path.startswith('/api/stock'):
            self.handle_stock_request()
        elif self.path.startswith('/api/sector'):
            self.handle_sector_request()
        elif self.path.startswith('/api/fractal'):
            self.handle_fractal_request()
        elif self.path.startswith('/api/boll'):
            self.handle_boll_request()
        elif self.path.startswith('/api/limit-up'):
            self.handle_limit_up_request()
        elif self.path == '/' or self.path == '':
            self.serve_file('index.html')
        else:
            self.serve_file(self.path.lstrip('/'))
    
    def serve_file(self, filepath):
        if filepath == '':
            filepath = 'index.html'
        
        abs_path = os.path.join(os.path.dirname(__file__), filepath)
        
        if not os.path.exists(abs_path) or not os.path.isfile(abs_path):
            self.send_error(404, 'File Not Found')
            return
        
        ext = os.path.splitext(filepath)[1].lower()
        mime_type = MIME_TYPES.get(ext, 'application/octet-stream')
        
        try:
            with open(abs_path, 'rb') as f:
                content = f.read()
            
            self.send_response(200)
            self.send_header('Content-Type', mime_type)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            self.send_error(500, f'Internal Server Error: {str(e)}')
    
    def handle_stock_request(self):
        try:
            parsed = urllib.parse.urlparse(self.path)
            params = urllib.parse.parse_qs(parsed.query)
            symbols = params.get('symbols', ['sh000001,sz399001'])[0]
            
            data = fetch_stock_data(symbols)
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
    
    def handle_sector_request(self):
        try:
            data = fetch_sector_data()
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
    
    def handle_fractal_request(self):
        try:
            data = fetch_fractal_data()
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
    
    def handle_boll_request(self):
        try:
            data = fetch_boll_data()
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
    
    def handle_limit_up_request(self):
        try:
            data = fetch_limit_up_stocks()
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
    
    def log_message(self, format, *args):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {args[0]}")

def fetch_boll_data():
    url = 'http://push2his.eastmoney.com/api/qt/stock/kline/get?secid=1.000001&fields1=f1,f2,f3,f4,f5,f6&fields2=f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61&klt=101&fqt=1&end=20500101&lmt=30'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'http://quote.eastmoney.com/',
        'Accept': '*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
    }
    
    try:
        request = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(request, timeout=10)
        raw_data = response.read().decode('utf-8')
        return calculate_boll(raw_data)
    except Exception as e:
        print(f"获取BOLL数据失败: {e}")
        return {'error': str(e)}

def fetch_limit_up_stocks():
    # 模拟涨停股数据
    # 实际应用中，应该使用真实的API获取数据
    limit_up_stocks = [
        {'name': '贵州茅台', 'code': '600519'},
        {'name': '宁德时代', 'code': '300750'},
        {'name': '比亚迪', 'code': '002594'},
        {'name': '中国平安', 'code': '601318'},
        {'name': '招商银行', 'code': '600036'},
        {'name': '腾讯控股', 'code': '00700'},
        {'name': '阿里巴巴', 'code': '09988'},
        {'name': '京东', 'code': '09618'}
    ]
    
    print(f"涨停股数据: {limit_up_stocks}")
    return {'stocks': limit_up_stocks}

def calculate_boll(raw_data):
    try:
        data = json.loads(raw_data)
        klines = data.get('data', {}).get('klines', [])
        
        if len(klines) < 20:
            return {'error': '数据不足'}
        
        close_prices = []
        for kline in klines:
            parts = kline.split(',')
            close_prices.append(float(parts[2]))
        
        current_price = close_prices[-1]
        
        ma20 = sum(close_prices[-20:]) / 20
        
        variance = sum((x - ma20) ** 2 for x in close_prices[-20:]) / 20
        std = variance ** 0.5
        
        upper = ma20 + 2 * std
        lower = ma20 - 2 * std
        
        if current_price > upper:
            text = f'上轨{upper:.2f}上'
            status = 'good'
        elif current_price > ma20:
            text = f'上轨{upper:.2f}下'
            status = 'bad'
        elif current_price > lower:
            text = f'中轨{ma20:.2f}下'
            status = 'bad'
        else:
            text = f'下轨{lower:.2f}下'
            status = 'bad'
        
        return {
            'upper': round(upper, 2),
            'middle': round(ma20, 2),
            'lower': round(lower, 2),
            'current': round(current_price, 2),
            'text': text,
            'status': status
        }
    except Exception as e:
        print(f"计算BOLL失败: {e}")
        return {'error': str(e)}

def fetch_fractal_data():
    url = 'https://quotes.sina.cn/cn/api/jsonp.php/var%20_kline=/CN_MarketDataService.getKLineData?symbol=sh000001&scale=240&datalen=3'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://finance.sina.com.cn/',
        'Accept': '*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
    }
    
    try:
        request = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(request, timeout=10)
        raw_data = response.read().decode('utf-8')
        return analyze_fractal(raw_data)
    except Exception as e:
        print(f"获取分型数据失败: {e}")
        return {'fractal': 'unknown', 'error': str(e)}

def analyze_fractal(raw_data):
    try:
        if not raw_data or len(raw_data) < 10:
            return {'fractal': 'unknown', 'name': '数据为空'}
        
        if 'var _kline=' in raw_data:
            json_str = raw_data.split('var _kline=')[1].split(';')[0].strip()
        else:
            json_str = raw_data.split('=')[1].rstrip(';')
        
        if json_str.startswith('(') and json_str.endswith(')'):
            json_str = json_str[1:-1]
        
        klines = json.loads(json_str)
        
        if len(klines) < 3:
            return {'fractal': 'unknown', 'name': '数据不足'}
        
        k1 = klines[-3]
        k2 = klines[-2]
        k3 = klines[-1]
        
        high1, low1 = float(k1['high']), float(k1['low'])
        high2, low2 = float(k2['high']), float(k2['low'])
        high3, low3 = float(k3['high']), float(k3['low'])
        
        is_bottom_fractal = (high2 < high1 and high2 < high3 and low2 < low1 and low2 < low3)
        is_top_fractal = (high2 > high1 and high2 > high3 and low2 > low1 and low2 > low3)
        
        if is_bottom_fractal:
            return {'fractal': 'bottom', 'name': '日底分型'}
        elif is_top_fractal:
            return {'fractal': 'top', 'name': '日顶分型'}
        else:
            return {'fractal': 'none', 'name': '无分型'}
            
    except Exception as e:
        print(f"分析分型失败: {e}, raw_data: {raw_data[:200] if raw_data else 'empty'}")
        return {'fractal': 'unknown', 'name': '解析失败', 'error': str(e)}

def fetch_sector_data():
    top_url = 'http://push2.eastmoney.com/api/qt/clist/get?pn=1&pz=10&po=1&np=1&fltt=2&invt=2&fid=f3&fs=m:90+t:2&fields=f12,f14,f2,f3'
    bottom_url = 'http://push2.eastmoney.com/api/qt/clist/get?pn=1&pz=10&po=0&np=1&fltt=2&invt=2&fid=f3&fs=m:90+t:2&fields=f12,f14,f2,f3'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'http://quote.eastmoney.com/',
        'Accept': '*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
    }
    
    sectors = []
    
    try:
        request = urllib.request.Request(top_url, headers=headers)
        response = urllib.request.urlopen(request, timeout=10)
        raw_data = response.read().decode('utf-8')
        data = json.loads(raw_data)
        diff = data.get('data', {}).get('diff', [])
        
        for item in diff[:3]:
            name = item.get('f14', '').strip()
            change_percent = item.get('f3', 0)
            if name and change_percent is not None:
                sectors.append({
                    'code': item.get('f12', ''),
                    'name': name,
                    'changePercent': float(change_percent),
                    'type': 'top'
                })
    except Exception as e:
        print(f"获取涨幅榜失败: {e}")
    
    try:
        request = urllib.request.Request(bottom_url, headers=headers)
        response = urllib.request.urlopen(request, timeout=10)
        raw_data = response.read().decode('utf-8')
        data = json.loads(raw_data)
        diff = data.get('data', {}).get('diff', [])
        
        for item in diff[:3]:
            name = item.get('f14', '').strip()
            change_percent = item.get('f3', 0)
            if name and change_percent is not None:
                sectors.append({
                    'code': item.get('f12', ''),
                    'name': name,
                    'changePercent': float(change_percent),
                    'type': 'bottom'
                })
    except Exception as e:
        print(f"获取跌幅榜失败: {e}")
    
    return {'sectors': sectors}

def fetch_stock_data(symbols):
    url = f'https://hq.sinajs.cn/list={symbols}'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://finance.sina.com.cn/',
        'Accept': '*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
    }
    
    request = urllib.request.Request(url, headers=headers)
    response = urllib.request.urlopen(request, timeout=10)
    
    raw_data = response.read().decode('gbk')
    
    result = parse_sina_data(raw_data)
    
    lb_data = fetch_volume_ratio()
    for code in result:
        if code in lb_data:
            result[code]['volumeRatio'] = lb_data[code]
    
    history_data = fetch_history_data()
    if 's_sh000001_yesterday' in history_data:
        result['s_sh000001']['yesterdayAmount'] = history_data['s_sh000001_yesterday']
    if 's_sz399001_yesterday' in history_data:
        result['s_sz399001']['yesterdayAmount'] = history_data['s_sz399001_yesterday']
    
    ma_data = fetch_ma_data()
    for code in result:
        if code in ma_data:
            result[code]['ma5'] = ma_data[code]
    
    return result

def fetch_volume_ratio():
    url = 'http://push2.eastmoney.com/api/qt/ulist.np/get?fltt=2&secids=1.000001,0.399001&fields=f2,f3,f4,f5,f6,f10'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'http://quote.eastmoney.com/',
        'Accept': '*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
    }
    
    try:
        request = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(request, timeout=10)
        raw_data = response.read().decode('utf-8')
        return parse_eastmoney_volume_ratio(raw_data)
    except Exception as e:
        print(f"获取量比数据失败: {e}")
        return {}

def parse_eastmoney_volume_ratio(raw_data):
    result = {}
    
    try:
        data = json.loads(raw_data)
        diff = data.get('data', {}).get('diff', [])
        
        if len(diff) >= 1:
            result['s_sh000001'] = float(diff[0].get('f10', 0)) if diff[0].get('f10') else 0
        if len(diff) >= 2:
            result['s_sz399001'] = float(diff[1].get('f10', 0)) if diff[1].get('f10') else 0
    except (json.JSONDecodeError, KeyError, ValueError) as e:
        print(f"解析量比数据失败: {e}")
    
    return result

def fetch_ma_data():
    result = {}
    
    # 获取上证指数5日均线
    sh_url = 'https://quotes.sina.cn/cn/api/jsonp.php/var%20_sh000001=/CN_MarketDataService.getKLineData?symbol=sh000001&scale=240&datalen=5'
    sz_url = 'https://quotes.sina.cn/cn/api/jsonp.php/var%20_sz399001=/CN_MarketDataService.getKLineData?symbol=sz399001&scale=240&datalen=5'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://finance.sina.com.cn/',
        'Accept': '*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
    }
    
    try:
        # 获取上证指数5日均线
        sh_request = urllib.request.Request(sh_url, headers=headers)
        sh_response = urllib.request.urlopen(sh_request, timeout=10)
        sh_raw = sh_response.read().decode('utf-8')
        sh_ma5 = calculate_ma5(sh_raw)
        if sh_ma5 > 0:
            result['s_sh000001'] = sh_ma5
        
        # 获取深证成指5日均线
        sz_request = urllib.request.Request(sz_url, headers=headers)
        sz_response = urllib.request.urlopen(sz_request, timeout=10)
        sz_raw = sz_response.read().decode('utf-8')
        sz_ma5 = calculate_ma5(sz_raw)
        if sz_ma5 > 0:
            result['s_sz399001'] = sz_ma5
            
        print(f"解析均线数据结果: {result}")
    except Exception as e:
        print(f"获取均线数据失败: {e}")
    
    return result

def fetch_history_data():
    result = {}
    
    url = 'http://push2.eastmoney.com/api/qt/ulist.np/get?fltt=2&secids=1.000001,0.399001&fields=f2,f3,f4,f5,f6,f10'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'http://quote.eastmoney.com/',
        'Accept': '*/*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
    }
    
    try:
        request = urllib.request.Request(url, headers=headers)
        response = urllib.request.urlopen(request, timeout=10)
        raw_data = response.read().decode('utf-8')
        
        data = json.loads(raw_data)
        diff = data.get('data', {}).get('diff', [])
        
        if len(diff) >= 1:
            sh_amount = float(diff[0].get('f6', 0)) if diff[0].get('f6') else 0
            result['s_sh000001'] = sh_amount
            print(f"上证指数 当日成交额: {sh_amount/100000000:.2f}亿")
        
        if len(diff) >= 2:
            sz_amount = float(diff[1].get('f6', 0)) if diff[1].get('f6') else 0
            result['s_sz399001'] = sz_amount
            print(f"深证成指 当日成交额: {sz_amount/100000000:.2f}亿")
    except Exception as e:
        print(f"获取实时成交额失败: {e}")
    
    yesterday_url = 'http://push2his.eastmoney.com/api/qt/stock/kline/get?secid=1.000001&fields1=f1,f2,f3,f4,f5,f6&fields2=f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61&klt=101&fqt=0&end=20500101&lmt=2'
    yesterday_url_sz = 'http://push2his.eastmoney.com/api/qt/stock/kline/get?secid=0.399001&fields1=f1,f2,f3,f4,f5,f6&fields2=f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61&klt=101&fqt=0&end=20500101&lmt=2'
    
    try:
        request = urllib.request.Request(yesterday_url, headers=headers)
        response = urllib.request.urlopen(request, timeout=10)
        raw_data = response.read().decode('utf-8')
        data = json.loads(raw_data)
        klines = data.get('data', {}).get('klines', [])
        
        if len(klines) >= 2:
            yesterday_kline = klines[-2]
            parts = yesterday_kline.split(',')
            yesterday_date = parts[0]
            yesterday_amount = float(parts[6]) if len(parts) > 6 else 0
            result['s_sh000001_yesterday'] = yesterday_amount
            print(f"上证指数 上一个交易日: {yesterday_date}, 成交额: {yesterday_amount/100000000:.2f}亿")
    except Exception as e:
        print(f"获取上证历史成交额失败: {e}")
    
    try:
        request = urllib.request.Request(yesterday_url_sz, headers=headers)
        response = urllib.request.urlopen(request, timeout=10)
        raw_data = response.read().decode('utf-8')
        data = json.loads(raw_data)
        klines = data.get('data', {}).get('klines', [])
        
        if len(klines) >= 2:
            yesterday_kline = klines[-2]
            parts = yesterday_kline.split(',')
            yesterday_date = parts[0]
            yesterday_amount = float(parts[6]) if len(parts) > 6 else 0
            result['s_sz399001_yesterday'] = yesterday_amount
            print(f"深证成指 上一个交易日: {yesterday_date}, 成交额: {yesterday_amount/100000000:.2f}亿")
    except Exception as e:
        print(f"获取深证历史成交额失败: {e}")
    
    return result

def calculate_ma5(raw_data):
    try:
        if not raw_data or len(raw_data) < 10:
            return 0
        
        if 'var _sh000001=' in raw_data:
            json_str = raw_data.split('var _sh000001=')[1].split(';')[0].strip()
        elif 'var _sz399001=' in raw_data:
            json_str = raw_data.split('var _sz399001=')[1].split(';')[0].strip()
        else:
            json_str = raw_data.split('=')[1].rstrip(';')
        
        if json_str.startswith('(') and json_str.endswith(')'):
            json_str = json_str[1:-1]
        
        klines = json.loads(json_str)
        
        if len(klines) < 5:
            return 0
        
        # 只取最近的5个交易日
        recent_klines = klines[-5:]
        sum_close = 0
        for kline in recent_klines:
            sum_close += float(kline.get('close', 0))
        
        # 除以5计算5日均线
        ma5 = sum_close / 5
        return ma5
    except Exception as e:
        print(f"计算MA5失败: {e}")
        return 0

def parse_sina_data(raw_data):
    result = {}
    lines = raw_data.strip().split('\n')
    
    for line in lines:
        if not line.strip():
            continue
        
        match = re.match(r'var hq_str_(\w+)="(.*)"', line)
        if not match:
            continue
        
        code = match.group(1)
        data_str = match.group(2)
        
        if not data_str:
            continue
        
        fields = data_str.split(',')
        
        is_index_simple = code.startswith('s_sh') or code.startswith('s_sz')
        
        if is_index_simple and len(fields) >= 6:
            name = fields[0]
            current = float(fields[1])
            change = float(fields[2])
            change_percent = float(fields[3])
            volume = float(fields[4]) if fields[4] else 0
            amount = float(fields[5]) * 10000 if fields[5] else 0
            
            result[code] = {
                'name': name,
                'current': current,
                'change': change,
                'changePercent': change_percent,
                'volume': volume,
                'amount': amount
            }
        elif len(fields) >= 10:
            name = fields[0]
            open_price = float(fields[1])
            prev_close = float(fields[2])
            current = float(fields[3])
            high = float(fields[4])
            low = float(fields[5])
            
            change = current - prev_close
            change_percent = (change / prev_close) * 100
            
            amount = float(fields[9]) if fields[9] else 0
            
            result[code] = {
                'name': name,
                'current': current,
                'open': open_price,
                'high': high,
                'low': low,
                'prevClose': prev_close,
                'change': change,
                'changePercent': change_percent,
                'amount': amount
            }
    
    return result

if __name__ == '__main__':
    with socketserver.TCPServer(('', PORT), StockProxyHandler) as httpd:
        print(f'股票数据代理服务器已启动')
        print(f'访问地址: http://localhost:{PORT}')
        print(f'API 端点: http://localhost:{PORT}/api/stock?symbols=sh000001,sz399001')
        print()
        print('请在浏览器中打开 http://localhost:3000 使用此应用')
        print('按 Ctrl+C 停止服务器')
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print('\n服务器已停止')
