#!/usr/bin/env python3
"""
股票技术分析脚本
计算技术指标、支撑位和压力位
"""

import json
import argparse
import sys
import os


def calculate_ma(data, period):
    """计算移动平均线"""
    if len(data) < period:
        return [None] * len(data)
    
    ma = []
    for i in range(len(data)):
        if i < period - 1:
            ma.append(None)
        else:
            ma.append(sum(data[i-period+1:i+1]) / period)
    return ma


def calculate_ema(data, period):
    """计算指数移动平均线"""
    if len(data) < period:
        return [None] * len(data)
    
    multiplier = 2 / (period + 1)
    ema_data = [data[0]]
    
    for i in range(1, len(data)):
        if i < period - 1:
            ema_data.append(data[i])
        else:
            ema_value = (data[i] - ema_data[-1]) * multiplier + ema_data[-1]
            ema_data.append(ema_value)
    return ema_data


def calculate_macd(close_prices, fast=12, slow=26, signal=9):
    """计算MACD指标"""
    if len(close_prices) < slow:
        return {'dif': [None] * len(close_prices), 'dea': [None] * len(close_prices), 'macd': [None] * len(close_prices)}
    
    ema_fast = calculate_ema(close_prices, fast)
    ema_slow = calculate_ema(close_prices, slow)
    
    dif = [f - s if f and s else None for f, s in zip(ema_fast, ema_slow)]
    
    dif_valid = [d if d is not None else 0 for d in dif]
    dea = calculate_ema(dif_valid, signal)
    
    macd = [(d - s) * 2 if d is not None and s is not None else None for d, s in zip(dif, dea)]
    
    return {'dif': dif, 'dea': dea, 'macd': macd}


def calculate_rsi(close_prices, period=14):
    """计算RSI指标"""
    if len(close_prices) < period + 1:
        return [None] * len(close_prices)
    
    deltas = [close_prices[i] - close_prices[i-1] for i in range(1, len(close_prices))]
    
    rsi = [None] * (period + 1)
    
    for i in range(period, len(deltas)):
        gains = [d if d > 0 else 0 for d in deltas[i-period+1:i+1]]
        losses = [-d if d < 0 else 0 for d in deltas[i-period+1:i+1]]
        
        avg_gain = sum(gains) / period
        avg_loss = sum(losses) / period
        
        if avg_loss == 0:
            rsi.append(100)
        else:
            rs = avg_gain / avg_loss
            rsi.append(100 - (100 / (1 + rs)))
    
    while len(rsi) < len(close_prices):
        rsi.insert(0, None)
    return rsi


def calculate_bollinger_bands(close_prices, period=20, std_dev=2):
    """计算布林带指标"""
    if len(close_prices) < period:
        return {'upper': [None] * len(close_prices), 'middle': [None] * len(close_prices), 'lower': [None] * len(close_prices)}
    
    ma = calculate_ma(close_prices, period)
    upper, lower = [], []
    
    for i in range(len(close_prices)):
        if i < period - 1:
            upper.append(None)
            lower.append(None)
        else:
            prices = close_prices[i-period+1:i+1]
            ma_val = ma[i]
            if ma_val is not None:
                variance = sum((p - ma_val) ** 2 for p in prices) / period
                std = variance ** 0.5
                upper.append(ma_val + std_dev * std)
                lower.append(ma_val - std_dev * std)
            else:
                upper.append(None)
                lower.append(None)
    
    return {'upper': upper, 'middle': ma, 'lower': lower}


def calculate_kdj(high_prices, low_prices, close_prices, period=9):
    """计算KDJ指标"""
    if len(close_prices) < period:
        return {'k': [None] * len(close_prices), 'd': [None] * len(close_prices), 'j': [None] * len(close_prices)}
    
    rsv = []
    for i in range(len(close_prices)):
        if i < period - 1:
            rsv.append(None)
        else:
            highs = high_prices[i-period+1:i+1]
            lows = low_prices[i-period+1:i+1]
            high_max, low_min = max(highs), min(lows)
            if high_max == low_min:
                rsv.append(50)
            else:
                rsv_val = (close_prices[i] - low_min) / (high_max - low_min) * 100
                rsv.append(rsv_val)
    
    k, d = [50], [50]
    for i in range(1, len(rsv)):
        if rsv[i] is None:
            k.append(None)
            d.append(None)
        else:
            k_val = (2/3) * (k[-1] if k[-1] is not None else 50) + (1/3) * rsv[i]
            d_val = (2/3) * (d[-1] if d[-1] is not None else 50) + (1/3) * k_val
            k.append(k_val)
            d.append(d_val)
    
    j = [3 * k[i] - 2 * d[i] if k[i] is not None and d[i] is not None else None for i in range(len(k))]
    return {'k': k, 'd': d, 'j': j}


def calculate_support_resistance(historical_data, current_price):
    """计算支撑位和压力位"""
    if not historical_data:
        return {'support_levels': [], 'resistance_levels': []}
    
    lows = [item['low'] for item in historical_data]
    highs = [item['high'] for item in historical_data]
    
    support_levels, resistance_levels = [], []
    
    for i in range(2, len(lows) - 2):
        if lows[i] < lows[i-1] and lows[i] < lows[i-2] and lows[i] < lows[i+1] and lows[i] < lows[i+2]:
            if lows[i] < current_price:
                support_levels.append({'price': round(lows[i], 2), 'date': historical_data[i]['date'], 'distance_pct': round((current_price - lows[i]) / current_price * 100, 2)})
    
    for i in range(2, len(highs) - 2):
        if highs[i] > highs[i-1] and highs[i] > highs[i-2] and highs[i] > highs[i+1] and highs[i] > highs[i+2]:
            if highs[i] > current_price:
                resistance_levels.append({'price': round(highs[i], 2), 'date': historical_data[i]['date'], 'distance_pct': round((highs[i] - current_price) / current_price * 100, 2)})
    
    support_levels.sort(key=lambda x: abs(x['price'] - current_price))
    resistance_levels.sort(key=lambda x: abs(x['price'] - current_price))
    
    return {'support_levels': support_levels[:3], 'resistance_levels': resistance_levels[:3]}


def detect_gaps(historical_data):
    """识别K线缺口"""
    if len(historical_data) < 2:
        return {'up_gaps': [], 'down_gaps': [], 'has_gaps': False}
    
    up_gaps, down_gaps = [], []
    
    for i in range(len(historical_data) - 1):
        today, yesterday = historical_data[i], historical_data[i + 1]
        
        if today['low'] > yesterday['high']:
            gap_size = today['low'] - yesterday['high']
            gap_pct = (gap_size / yesterday['high']) * 100
            up_gaps.append({'date': today['date'], 'yesterday_date': yesterday['date'], 'yesterday_high': round(yesterday['high'], 2), 'today_low': round(today['low'], 2), 'gap_size': round(gap_size, 2), 'gap_pct': round(gap_pct, 2), 'price_range': [round(yesterday['high'], 2), round(today['low'], 2)], 'role': '支撑位', 'strength': '强' if gap_pct > 2 else ('中' if gap_pct > 1 else '弱')})
        
        elif today['high'] < yesterday['low']:
            gap_size = yesterday['low'] - today['high']
            gap_pct = (gap_size / yesterday['low']) * 100
            down_gaps.append({'date': today['date'], 'yesterday_date': yesterday['date'], 'yesterday_low': round(yesterday['low'], 2), 'today_high': round(today['high'], 2), 'gap_size': round(gap_size, 2), 'gap_pct': round(gap_pct, 2), 'price_range': [round(today['high'], 2), round(yesterday['low'], 2)], 'role': '压力位', 'strength': '强' if gap_pct > 2 else ('中' if gap_pct > 1 else '弱')})
    
    return {'up_gaps': up_gaps, 'down_gaps': down_gaps, 'has_gaps': len(up_gaps) > 0 or len(down_gaps) > 0}


def analyze_ma_trend(ma5, ma10, ma20, ma60):
    """分析均线排列趋势"""
    if not all([ma5, ma10, ma20, ma60]):
        return {'trend': '数据不足', 'description': '数据不足，无法判断趋势'}
    
    ma5_latest, ma10_latest = ma5[-1], ma10[-1]
    ma20_latest, ma60_latest = ma20[-1], ma60[-1]
    
    if not all([ma5_latest, ma10_latest, ma20_latest, ma60_latest]):
        return {'trend': '数据不足', 'description': '数据不足，无法判断趋势'}
    
    if ma5_latest > ma10_latest > ma20_latest > ma60_latest:
        return {'trend': '多头排列', 'description': '均线呈多头排列，短期趋势向上', 'strength': '强'}
    elif ma5_latest < ma10_latest < ma20_latest < ma60_latest:
        return {'trend': '空头排列', 'description': '均线呈空头排列，短期趋势向下', 'strength': '强'}
    elif ma5_latest > ma10_latest and ma10_latest < ma20_latest:
        return {'trend': '缠绕整理', 'description': '均线缠绕，趋势不明', 'strength': '弱'}
    elif ma5_latest > ma10_latest > ma20_latest:
        return {'trend': '短期向上', 'description': '短期均线向上', 'strength': '中'}
    elif ma5_latest < ma10_latest < ma20_latest:
        return {'trend': '短期向下', 'description': '短期均线向下', 'strength': '中'}
    else:
        return {'trend': '震荡', 'description': '均线排列不明确', 'strength': '弱'}


def analyze_macd_signal(macd_data):
    """分析MACD信号"""
    dif, dea, macd = macd_data['dif'], macd_data['dea'], macd_data['macd']
    
    if not all([dif, dea, macd]):
        return {'signal': ['数据不足'], 'description': '数据不足'}
    
    dif_latest, dea_latest = dif[-1], dea[-1]
    macd_latest = macd[-1]
    
    if not all([dif_latest, dea_latest, macd_latest]):
        return {'signal': ['数据不足'], 'description': '数据不足'}
    
    dif_prev, dea_prev = dif[-2] if len(dif) > 1 else None, dea[-2] if len(dea) > 1 else None
    
    signals = []
    if dif_prev is not None and dea_prev is not None:
        if dif_prev <= dea_prev and dif_latest > dea_latest:
            signals.append('金叉（买入信号）')
        if dif_prev >= dea_prev and dif_latest < dea_latest:
            signals.append('死叉（卖出信号）')
    
    if len(macd) > 1 and macd[-2] is not None:
        if macd_latest > 0 and macd[-2] > 0:
            signals.append('MACD红柱放大' if macd_latest > macd[-2] else 'MACD红柱缩小')
        elif macd_latest < 0 and macd[-2] < 0:
            signals.append('MACD绿柱缩小' if macd_latest > macd[-2] else 'MACD绿柱放大')
    
    if not signals:
        signals.append('无明显信号')
    
    return {'signal': signals, 'dif': round(dif_latest, 4), 'dea': round(dea_latest, 4), 'macd': round(macd_latest, 4)}


def analyze_rsi_signal(rsi_data):
    """分析RSI信号"""
    if not rsi_data:
        return {'signal': '数据不足', 'description': '数据不足'}
    
    rsi_latest = None
    for i in range(len(rsi_data) - 1, -1, -1):
        if rsi_data[i] is not None:
            rsi_latest = rsi_data[i]
            break
    
    if rsi_latest is None:
        return {'signal': '数据不足', 'description': '数据不足'}
    
    if rsi_latest >= 80:
        return {'value': round(rsi_latest, 2), 'signal': '严重超买', 'description': f'RSI={rsi_latest:.2f}，严重超买，回调风险较大'}
    elif rsi_latest >= 70:
        return {'value': round(rsi_latest, 2), 'signal': '超买', 'description': f'RSI={rsi_latest:.2f}，超买区域，注意回调风险'}
    elif rsi_latest <= 20:
        return {'value': round(rsi_latest, 2), 'signal': '严重超卖', 'description': f'RSI={rsi_latest:.2f}，严重超卖，可能存在反弹机会'}
    elif rsi_latest <= 30:
        return {'value': round(rsi_latest, 2), 'signal': '超卖', 'description': f'RSI={rsi_latest:.2f}，超卖区域，可能存在反弹'}
    else:
        return {'value': round(rsi_latest, 2), 'signal': '正常', 'description': f'RSI={rsi_latest:.2f}，处于正常区间'}


def analyze_volume(historical_data):
    """分析成交量"""
    if len(historical_data) < 5:
        return {'description': '数据不足', 'signal': '不足'}
    
    volumes = [item['volume'] for item in historical_data]
    avg_volume = sum(volumes[-5:]) / min(5, len(volumes))
    latest_volume = volumes[-1]
    volume_ratio = latest_volume / avg_volume if avg_volume > 0 else 0
    
    if volume_ratio >= 2:
        return {'description': '成交量显著放大', 'volume_ratio': round(volume_ratio, 2), 'signal': '放量'}
    elif volume_ratio >= 1.5:
        return {'description': '成交量适度放大', 'volume_ratio': round(volume_ratio, 2), 'signal': '温和放量'}
    elif volume_ratio <= 0.5:
        return {'description': '成交量显著萎缩', 'volume_ratio': round(volume_ratio, 2), 'signal': '缩量'}
    else:
        return {'description': '成交量正常', 'volume_ratio': round(volume_ratio, 2), 'signal': '正常'}


def analyze_candlestick_patterns(historical_data):
    """分析K线形态"""
    if len(historical_data) < 1:
        return {'patterns': [], 'description': '数据不足'}
    
    latest = historical_data[0]
    body = abs(latest['close'] - latest['open'])
    range_price = latest['high'] - latest['low'] if latest['high'] != latest['low'] else 1
    upper_shadow = latest['high'] - max(latest['open'], latest['close'])
    lower_shadow = min(latest['open'], latest['close']) - latest['low']
    
    patterns = []
    if body < range_price * 0.1:
        patterns.append('十字星')
    elif upper_shadow > body * 2 and lower_shadow < body * 0.5:
        patterns.append('射击之星')
    elif lower_shadow > body * 2 and upper_shadow < body * 0.5:
        patterns.append('锤子线')
    elif latest['close'] > latest['open'] and body > range_price * 0.7:
        patterns.append('大阳线')
    elif latest['close'] < latest['open'] and body > range_price * 0.7:
        patterns.append('大阴线')
    
    return {'patterns': patterns, 'description': patterns[0] if patterns else '无明显形态'}


def predict_next_days(analysis_result, historical_data=None):
    """预测未来走势"""
    trend_score = 0
    
    ma_trend = analysis_result.get('trend_analysis', {})
    if ma_trend.get('trend') == '多头排列':
        trend_score += 3
    elif ma_trend.get('trend') == '短期向上':
        trend_score += 1
    elif ma_trend.get('trend') == '空头排列':
        trend_score -= 3
    elif ma_trend.get('trend') == '短期向下':
        trend_score -= 1
    
    macd_signal = analysis_result.get('technical_indicators', {}).get('macd', {})
    signals = macd_signal.get('signal', [])
    if '金叉（买入信号）' in signals:
        trend_score += 2
    if '死叉（卖出信号）' in signals:
        trend_score -= 2
    
    rsi_signal = analysis_result.get('technical_indicators', {}).get('rsi', {})
    rsi_value = rsi_signal.get('value', 50)
    if rsi_value < 30:
        trend_score += 1
    elif rsi_value > 70:
        trend_score -= 1
    
    volume = analysis_result.get('volume_analysis', {})
    if volume.get('signal') == '放量':
        trend_score += 1 if trend_score > 0 else -1
    
    gap = analysis_result.get('gap_analysis', {})
    if gap.get('up_gaps'):
        trend_score += 1
    if gap.get('down_gaps'):
        trend_score -= 1
    
    if trend_score >= 3:
        prediction, probability = '上涨', min(80, 50 + trend_score * 5)
    elif trend_score >= 1:
        prediction, probability = '震荡偏涨', min(70, 50 + trend_score * 5)
    elif trend_score >= -1:
        prediction, probability = '震荡', 50
    elif trend_score >= -3:
        prediction, probability = '震荡偏跌', max(30, 50 + trend_score * 5)
    else:
        prediction, probability = '下跌', max(20, 50 + trend_score * 5)
    
    return {'prediction': prediction, 'probability': probability, 'trend_score': trend_score, 'summary': f"综合评分: {trend_score}"}


def generate_recommendation(analysis_result, prediction_result):
    """生成操作建议"""
    current_price = analysis_result.get('current_price', 0)
    support_levels = analysis_result.get('support_resistance', {}).get('support_levels', [])
    resistance_levels = analysis_result.get('support_resistance', {}).get('resistance_levels', [])
    
    prediction = prediction_result.get('prediction', '震荡')
    probability = prediction_result.get('probability', 50)
    ma_trend = analysis_result.get('trend_analysis', {}).get('trend', '震荡')
    rsi_signal = analysis_result.get('technical_indicators', {}).get('rsi', {})
    rsi_value = rsi_signal.get('value', 50)
    
    if prediction == '上涨' and probability >= 70:
        action, reason = ('买入/持有', '多项技术指标显示上涨趋势') if rsi_value < 70 else ('持有/观望', '趋势上涨但RSI超买')
    elif prediction == '下跌' and probability >= 70:
        action, reason = '卖出/观望', '多项技术指标显示下跌趋势'
    elif ma_trend == '多头排列' and rsi_value < 70:
        action, reason = '买入/持有', '均线多头排列'
    elif ma_trend == '空头排列' or rsi_value > 70:
        action, reason = '卖出/观望', '趋势偏弱或RSI超买'
    else:
        action, reason = '观望', '趋势不明朗'
    
    buy_price = support_levels[0]['price'] if support_levels else None
    stop_loss = round(buy_price * 0.95, 2) if buy_price else None
    sell_price = resistance_levels[0]['price'] if resistance_levels else None
    
    return {'action': action, 'reason': reason, 'buy_price': buy_price, 'sell_price': sell_price, 'stop_loss': stop_loss, 'risk_tips': '股票市场有风险，投资需谨慎；本分析仅供参考，不构成投资建议'}


def get_latest_value(data_list):
    """获取列表中最后一个非None值"""
    for i in range(len(data_list) - 1, -1, -1):
        if data_list[i] is not None:
            return round(data_list[i], 2)
    return None


def perform_analysis(data_file):
    """执行完整的技术分析"""
    if not os.path.exists(data_file):
        print(f"错误：数据文件不存在 - {data_file}")
        return None
    
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"错误：读取数据文件失败 - {str(e)}")
        return None
    
    historical_data = data.get('historical', [])
    real_time_data = data.get('real_time', {})
    
    if not historical_data:
        print("错误：没有历史数据")
        return None
    
    close_prices = [item['close'] for item in historical_data]
    high_prices = [item['high'] for item in historical_data]
    low_prices = [item['low'] for item in historical_data]
    
    current_price = real_time_data.get('current', close_prices[-1])
    
    ma5 = calculate_ma(close_prices, 5)
    ma10 = calculate_ma(close_prices, 10)
    ma20 = calculate_ma(close_prices, 20)
    ma60 = calculate_ma(close_prices, 60)
    
    macd_data = calculate_macd(close_prices)
    rsi_data = calculate_rsi(close_prices)
    bollinger = calculate_bollinger_bands(close_prices)
    kdj_data = calculate_kdj(high_prices, low_prices, close_prices)
    
    support_resistance = calculate_support_resistance(historical_data, current_price)
    gap_analysis = detect_gaps(historical_data)
    ma_trend = analyze_ma_trend(ma5, ma10, ma20, ma60)
    macd_signal = analyze_macd_signal(macd_data)
    rsi_signal = analyze_rsi_signal(rsi_data)
    volume_analysis = analyze_volume(historical_data)
    candlestick = analyze_candlestick_patterns(historical_data[:5])
    
    kdj_latest = None
    if kdj_data['k'] and kdj_data['d']:
        kdj_latest = {'k': get_latest_value(kdj_data['k']), 'd': get_latest_value(kdj_data['d']), 'j': get_latest_value(kdj_data['j'])}
    
    analysis_result = {
        'stock_code': data.get('stock_code'),
        'stock_name': real_time_data.get('name', ''),
        'current_price': current_price,
        'analysis_time': data.get('fetch_time', ''),
        'technical_indicators': {
            'ma5': get_latest_value(ma5), 'ma10': get_latest_value(ma10),
            'ma20': get_latest_value(ma20), 'ma60': get_latest_value(ma60),
            'macd': macd_signal, 'rsi': rsi_signal,
            'bollinger': {'upper': get_latest_value(bollinger['upper']), 'middle': get_latest_value(bollinger['middle']), 'lower': get_latest_value(bollinger['lower'])} if bollinger else None,
            'kdj': kdj_latest
        },
        'support_resistance': support_resistance,
        'gap_analysis': gap_analysis,
        'trend_analysis': ma_trend,
        'volume_analysis': volume_analysis,
        'candlestick_patterns': candlestick
    }
    
    prediction = predict_next_days(analysis_result, historical_data)
    recommendation = generate_recommendation(analysis_result, prediction)
    
    analysis_result['prediction'] = prediction
    analysis_result['recommendation'] = recommendation
    
    return analysis_result


def print_analysis(analysis_result):
    """打印分析结果"""
    if not analysis_result:
        return
    
    print(f"\n{'='*60}")
    print(f"  股票技术分析报告")
    print(f"{'='*60}")
    print(f"股票代码: {analysis_result['stock_code']}")
    print(f"股票名称: {analysis_result['stock_name']}")
    print(f"当前价格: {analysis_result['current_price']:.2f}")
    print(f"分析时间: {analysis_result['analysis_time']}")
    
    print(f"\n{'─'*60}")
    print("【技术指标】")
    ti = analysis_result['technical_indicators']
    print(f"均线: MA5={ti['ma5']} MA10={ti['ma10']} MA20={ti['ma20']} MA60={ti['ma60']}")
    
    macd = ti.get('macd', {})
    print(f"\nMACD: DIF={macd.get('dif')} DEA={macd.get('dea')} MACD={macd.get('macd')}")
    print(f"信号: {', '.join(macd.get('signal', []))}")
    
    rsi = ti.get('rsi', {})
    print(f"\nRSI: {rsi.get('value')} - {rsi.get('signal')}")
    
    bb = ti.get('bollinger', {})
    if bb:
        print(f"布林带: 上轨={bb.get('upper')} 中轨={bb.get('middle')} 下轨={bb.get('lower')}")
    
    kdj = ti.get('kdj', {})
    if kdj:
        print(f"KDJ: K={kdj.get('k')} D={kdj.get('d')} J={kdj.get('j')}")
    
    print(f"\n{'─'*60}")
    print("【趋势分析】")
    ta = analysis_result['trend_analysis']
    print(f"趋势: {ta.get('trend')} | 强度: {ta.get('strength', 'N/A')}")
    print(f"说明: {ta.get('description', '')}")
    
    print(f"\n{'─'*60}")
    print("【支撑位和压力位】")
    sr = analysis_result['support_resistance']
    
    print("支撑位:", ', '.join([f"{s['price']:.2f}(-{s['distance_pct']:.1f}%)" for s in sr.get('support_levels', [])]) or "无")
    print("压力位:", ', '.join([f"{s['price']:.2f}(+{s['distance_pct']:.1f}%)" for s in sr.get('resistance_levels', [])]) or "无")
    
    print(f"\n{'─'*60}")
    print("【缺口分析】")
    ga = analysis_result['gap_analysis']
    if not ga.get('has_gaps'):
        print("✓ 未见明显缺口")
    else:
        if ga.get('up_gaps'):
            print("向上缺口:", ', '.join([f"{g['date']}({g['gap_pct']:.2f}%)" for g in ga['up_gaps']]))
        if ga.get('down_gaps'):
            print("向下缺口:", ', '.join([f"{g['date']}({g['gap_pct']:.2f}%)" for g in ga['down_gaps']]))
    
    print(f"\n{'─'*60}")
    print("【走势预测】")
    pred = analysis_result.get('prediction', {})
    print(f"预测: {pred.get('prediction')} (概率: {pred.get('probability')}%)")
    print(f"评分: {pred.get('trend_score')}")
    
    print(f"\n{'─'*60}")
    print("【操作建议】")
    rec = analysis_result.get('recommendation', {})
    print(f"操作: {rec.get('action')}")
    print(f"理由: {rec.get('reason')}")
    if rec.get('buy_price'):
        print(f"建议买入价: {rec['buy_price']:.2f}")
    if rec.get('sell_price'):
        print(f"建议卖出价: {rec['sell_price']:.2f}")
    if rec.get('stop_loss'):
        print(f"止损位: {rec['stop_loss']:.2f}")
    print(f"\n风险提示: {rec.get('risk_tips')}")
    
    print(f"\n{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(description='股票技术分析')
    parser.add_argument('--data_file', required=True, help='股票数据文件路径')
    parser.add_argument('--output', help='分析结果输出文件路径（可选）')
    
    args = parser.parse_args()
    
    print(f"正在分析股票数据: {args.data_file}")
    
    analysis_result = perform_analysis(args.data_file)
    
    if analysis_result:
        print_analysis(analysis_result)
        
        if args.output:
            try:
                with open(args.output, 'w', encoding='utf-8') as f:
                    json.dump(analysis_result, f, ensure_ascii=False, indent=2)
                print(f"分析结果已保存到: {args.output}")
            except Exception as e:
                print(f"保存失败: {str(e)}")
        
        print("✓ 技术分析完成")
    else:
        print("✗ 分析失败")
        sys.exit(1)


if __name__ == '__main__':
    main()
