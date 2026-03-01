#!/usr/bin/env python3
"""
股票分析单元测试
测试各个功能模块
"""

import unittest
import json
import sys
import os

# 添加scripts目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

# 导入被测试模块
import importlib.util
spec = importlib.util.spec_from_file_location("fetch_stock_data", 
    os.path.join(os.path.dirname(__file__), '..', 'scripts', 'fetch_stock_data.py'))
fetch_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch_module)

spec2 = importlib.util.spec_from_file_location("analyze_stock",
    os.path.join(os.path.dirname(__file__), '..', 'scripts', 'analyze_stock.py'))
analyze_module = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(analyze_module)


class TestStockCodeValidation(unittest.TestCase):
    """测试股票代码格式验证"""
    
    def test_valid_6_digit_a_stock(self):
        """测试有效的6位A股代码"""
        is_valid, msg = fetch_module.validate_stock_code('000001')
        self.assertTrue(is_valid)
        
        is_valid, msg = fetch_module.validate_stock_code('600000')
        self.assertTrue(is_valid)
        
        is_valid, msg = fetch_module.validate_stock_code('300001')
        self.assertTrue(is_valid)
    
    def test_valid_prefixed_a_stock(self):
        """测试带前缀的A股代码"""
        is_valid, msg = fetch_module.validate_stock_code('sh600000')
        self.assertTrue(is_valid)
        
        is_valid, msg = fetch_module.validate_stock_code('sz000001')
        self.assertTrue(is_valid)
    
    def test_invalid_code(self):
        """测试无效股票代码"""
        is_valid, msg = fetch_module.validate_stock_code('')
        self.assertFalse(is_valid)
        
        is_valid, msg = fetch_module.validate_stock_code('123')
        self.assertFalse(is_valid)
        
        is_valid, msg = fetch_module.validate_stock_code('1234567')
        self.assertFalse(is_valid)


class TestStockCodeFormatting(unittest.TestCase):
    """测试股票代码格式化"""
    
    def test_format_a_stock(self):
        """测试A股代码格式化"""
        self.assertEqual(fetch_module.format_stock_code('000001'), 'sz000001')
        self.assertEqual(fetch_module.format_stock_code('600000'), 'sh600000')
        self.assertEqual(fetch_module.format_stock_code('300001'), 'sz300001')
    
    def test_format_with_prefix(self):
        """测试带前缀的代码"""
        self.assertEqual(fetch_module.format_stock_code('sh600000'), 'sh600000')
        self.assertEqual(fetch_module.format_stock_code('SZ000001'), 'sz000001')


class TestCalculateChange(unittest.TestCase):
    """测试涨跌幅计算"""
    
    def test_normal_change(self):
        """测试正常涨跌幅计算"""
        data = {
            'current': 10.50,
            'pre_close': 10.00
        }
        result = fetch_module.calculate_change(data)
        
        self.assertEqual(result['change'], 0.50)
        self.assertAlmostEqual(result['change_percent'], 5.0, places=2)
    
    def test_negative_change(self):
        """测试下跌"""
        data = {
            'current': 9.50,
            'pre_close': 10.00
        }
        result = fetch_module.calculate_change(data)
        
        self.assertEqual(result['change'], -0.50)
        self.assertAlmostEqual(result['change_percent'], -5.0, places=2)
    
    def test_no_data(self):
        """测试无数据"""
        result = fetch_module.calculate_change(None)
        self.assertIsNone(result)


class TestTechnicalIndicators(unittest.TestCase):
    """测试技术指标计算"""
    
    def test_calculate_ma(self):
        """测试移动平均线计算"""
        data = [10, 11, 12, 13, 14, 15, 16, 17, 18, 19]
        
        ma5 = analyze_module.calculate_ma(data, 5)
        self.assertEqual(ma5[-1], 17.0)  # (15+16+17+18+19)/5 = 17
        
        ma10 = analyze_module.calculate_ma(data, 10)
        self.assertEqual(ma10[-1], 14.5)  # (10+11+...+19)/10 = 14.5
    
    def test_calculate_ma_short_data(self):
        """测试数据不足的情况"""
        data = [10, 11, 12]
        
        ma5 = analyze_module.calculate_ma(data, 5)
        self.assertEqual(len(ma5), 3)
        self.assertTrue(all(v is None for v in ma5))
    
    def test_calculate_macd(self):
        """测试MACD计算"""
        # 创建上涨的价格数据
        close_prices = list(range(100, 120))
        
        macd = analyze_module.calculate_macd(close_prices)
        
        self.assertIn('dif', macd)
        self.assertIn('dea', macd)
        self.assertIn('macd', macd)
        self.assertEqual(len(macd['dif']), len(close_prices))
    
    def test_calculate_rsi(self):
        """测试RSI计算"""
        # 上涨数据
        close_prices = [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25]
        
        rsi = analyze_module.calculate_rsi(close_prices)
        
        self.assertIsNotNone(rsi)
        self.assertTrue(len(rsi) > 0)
        
        # 最后一个RSI应该是超买状态（因为连续上涨）
        latest_rsi = None
        for v in reversed(rsi):
            if v is not None:
                latest_rsi = v
                break
        self.assertIsNotNone(latest_rsi)
        self.assertGreater(latest_rsi, 50)
    
    def test_calculate_bollinger_bands(self):
        """测试布林带计算"""
        close_prices = list(range(100, 125))
        
        bb = analyze_module.calculate_bollinger_bands(close_prices)
        
        self.assertIn('upper', bb)
        self.assertIn('middle', bb)
        self.assertIn('lower', bb)
        
        # 布林带应该满足上轨 > 中轨 > 下轨
        latest = -1
        if bb['upper'][latest] and bb['middle'][latest] and bb['lower'][latest]:
            self.assertGreater(bb['upper'][latest], bb['middle'][latest])
            self.assertGreater(bb['middle'][latest], bb['lower'][latest])
    
    def test_calculate_kdj(self):
        """测试KDJ计算"""
        close_prices = list(range(100, 120))
        high_prices = [p + 2 for p in close_prices]
        low_prices = [p - 2 for p in close_prices]
        
        kdj = analyze_module.calculate_kdj(high_prices, low_prices, close_prices)
        
        self.assertIn('k', kdj)
        self.assertIn('d', kdj)
        self.assertIn('j', kdj)


class TestSupportResistance(unittest.TestCase):
    """测试支撑位和压力位"""
    
    def test_calculate_support_resistance(self):
        """测试支撑位压力位计算"""
        # 模拟一个有明显高低点的K线数据
        historical_data = [
            {'date': '2026-01-01', 'open': 10, 'high': 11, 'low': 9.5, 'close': 10.5, 'volume': 1000},
            {'date': '2026-01-02', 'open': 10.5, 'high': 11.5, 'low': 10, 'close': 11, 'volume': 1100},
            {'date': '2026-01-03', 'open': 11, 'high': 12, 'low': 10.8, 'close': 11.5, 'volume': 1200},
            {'date': '2026-01-04', 'open': 11.5, 'high': 13, 'low': 11.5, 'close': 12.5, 'volume': 1300},  # 高点
            {'date': '2026-01-05', 'open': 12.5, 'high': 12.8, 'low': 12, 'close': 12.3, 'volume': 900},
            {'date': '2026-01-06', 'open': 12.3, 'high': 12.5, 'low': 10, 'close': 10.2, 'volume': 1500},  # 低点
            {'date': '2026-01-07', 'open': 10.2, 'high': 10.8, 'low': 10, 'close': 10.5, 'volume': 800},
            {'date': '2026-01-08', 'open': 10.5, 'high': 10.9, 'low': 10.4, 'close': 10.7, 'volume': 700},
            {'date': '2026-01-09', 'open': 10.7, 'high': 11, 'low': 10.6, 'close': 10.8, 'volume': 750},
            {'date': '2026-01-10', 'open': 10.8, 'high': 11.2, 'low': 10.7, 'close': 11, 'volume': 850},
        ]
        
        current_price = 11.0
        result = analyze_module.calculate_support_resistance(historical_data, current_price)
        
        self.assertIn('support_levels', result)
        self.assertIn('resistance_levels', result)


class TestGapDetection(unittest.TestCase):
    """测试缺口识别"""
    
    def test_detect_up_gap(self):
        """测试向上缺口识别"""
        historical_data = [
            {'date': '2026-01-02', 'open': 11.5, 'high': 12, 'low': 11.5, 'close': 12, 'volume': 1000},
            {'date': '2026-01-01', 'open': 10, 'high': 10.5, 'low': 10, 'close': 10.5, 'volume': 900},
        ]
        
        result = analyze_module.detect_gaps(historical_data)
        
        self.assertTrue(result['has_gaps'])
        self.assertEqual(len(result['up_gaps']), 1)
        self.assertEqual(result['up_gaps'][0]['role'], '支撑位')
    
    def test_detect_down_gap(self):
        """测试向下缺口识别"""
        historical_data = [
            {'date': '2026-01-02', 'open': 9, 'high': 9.5, 'low': 9, 'close': 9.5, 'volume': 1000},
            {'date': '2026-01-01', 'open': 11, 'high': 11.5, 'low': 11, 'close': 11.5, 'volume': 900},
        ]
        
        result = analyze_module.detect_gaps(historical_data)
        
        self.assertTrue(result['has_gaps'])
        self.assertEqual(len(result['down_gaps']), 1)
        self.assertEqual(result['down_gaps'][0]['role'], '压力位')
    
    def test_no_gap(self):
        """测试无缺口"""
        historical_data = [
            {'date': '2026-01-02', 'open': 10.5, 'high': 11, 'low': 10, 'close': 10.5, 'volume': 1000},
            {'date': '2026-01-01', 'open': 10, 'high': 11, 'low': 9.5, 'close': 10.5, 'volume': 900},
        ]
        
        result = analyze_module.detect_gaps(historical_data)
        
        self.assertFalse(result['has_gaps'])


class TestTrendAnalysis(unittest.TestCase):
    """测试趋势分析"""
    
    def test_bullish_ma_trend(self):
        """测试多头排列"""
        ma5 = [12, 12.2, 12.4, 12.6, 12.8]
        ma10 = [12, 12.1, 12.2, 12.3, 12.4]
        ma20 = [12, 12.0, 12.1, 12.2, 12.3]
        ma60 = [12, 11.9, 11.95, 12.0, 12.05]
        
        result = analyze_module.analyze_ma_trend(ma5, ma10, ma20, ma60)
        
        self.assertEqual(result['trend'], '多头排列')
        self.assertEqual(result['strength'], '强')
    
    def test_bearish_ma_trend(self):
        """测试空头排列"""
        ma5 = [12, 11.8, 11.6, 11.4, 11.2]
        ma10 = [12, 11.9, 11.8, 11.7, 11.6]
        ma20 = [12, 12.0, 11.9, 11.85, 11.8]
        ma60 = [12, 12.1, 12.05, 12.0, 11.95]
        
        result = analyze_module.analyze_ma_trend(ma5, ma10, ma20, ma60)
        
        self.assertEqual(result['trend'], '空头排列')
        self.assertEqual(result['strength'], '强')


class TestMACDSignal(unittest.TestCase):
    """测试MACD信号分析"""
    
    def test_golden_cross(self):
        """测试金叉"""
        macd_data = {
            'dif': [0.01, 0.02, 0.005, 0.01],
            'dea': [0.015, 0.018, 0.008, 0.006],
            'macd': [-0.01, 0.004, -0.006, 0.008]
        }
        
        result = analyze_module.analyze_macd_signal(macd_data)
        
        self.assertIn('金叉（买入信号）', result['signal'])
    
    def test_dead_cross(self):
        """测试死叉 - DIF从上方穿过DEA"""
        # DIF上穿DEA为金叉，DIF下穿DEA为死叉
        # 前一天 DIF > DEA = 0.02 > 0.015 (DIF在上)
        # 今天 DIF < DEA = 0.008 < 0.012 (DIF在下) - 死叉
        macd_data = {
            'dif': [0.01, 0.02, 0.02, 0.008],   # 第二天 DIF=0.02 > DEA=0.015 在上
            'dea': [0.01, 0.015, 0.018, 0.012], # 第四天 DIF=0.008 < DEA=0.012 在下 = 死叉
            'macd': [0, 0.01, 0.004, -0.008]
        }
        
        result = analyze_module.analyze_macd_signal(macd_data)
        
        # 死叉应该被检测到
        self.assertIn('死叉（卖出信号）', result['signal'])


class TestRSISignal(unittest.TestCase):
    """测试RSI信号分析"""
    
    def test_overbought(self):
        """测试超买"""
        rsi_data = [50, 60, 70, 75, 80]
        
        result = analyze_module.analyze_rsi_signal(rsi_data)
        
        self.assertIn('超买', result['signal'])
    
    def test_oversold(self):
        """测试超卖"""
        rsi_data = [50, 40, 30, 25, 20]
        
        result = analyze_module.analyze_rsi_signal(rsi_data)
        
        self.assertIn('超卖', result['signal'])
    
    def test_normal(self):
        """测试正常区间"""
        rsi_data = [50, 55, 52, 58, 55]
        
        result = analyze_module.analyze_rsi_signal(rsi_data)
        
        self.assertEqual(result['signal'], '正常')


class TestVolumeAnalysis(unittest.TestCase):
    """测试成交量分析"""
    
    def test_volume_surge(self):
        """测试成交量放大"""
        historical_data = [
            {'volume': 1000},
            {'volume': 1000},
            {'volume': 1000},
            {'volume': 1000},
            {'volume': 1000},
            {'volume': 3000},  # 显著放大，超过2倍
        ]
        
        result = analyze_module.analyze_volume(historical_data)
        
        self.assertIn(result['signal'], ['放量', '温和放量'])


class TestPrediction(unittest.TestCase):
    """测试走势预测"""
    
    def test_bullish_prediction(self):
        """测试看涨预测"""
        analysis_result = {
            'trend_analysis': {'trend': '多头排列', 'strength': '强'},
            'technical_indicators': {
                'macd': {'signal': ['金叉（买入信号）']},
                'rsi': {'value': 45}
            },
            'volume_analysis': {'signal': '放量'},
            'gap_analysis': {'up_gaps': [{'date': 'test'}]}
        }
        
        result = analyze_module.predict_next_days(analysis_result)
        
        self.assertIn(result['prediction'], ['上涨', '震荡偏涨'])
    
    def test_bearish_prediction(self):
        """测试看跌预测"""
        analysis_result = {
            'trend_analysis': {'trend': '空头排列', 'strength': '强'},
            'technical_indicators': {
                'macd': {'signal': ['死叉（卖出信号）']},
                'rsi': {'value': 75}
            },
            'volume_analysis': {'signal': '放量'},
            'gap_analysis': {'down_gaps': [{'date': 'test'}]}
        }
        
        result = analyze_module.predict_next_days(analysis_result)
        
        self.assertIn(result['prediction'], ['下跌', '震荡偏跌'])


class TestRecommendation(unittest.TestCase):
    """测试操作建议"""
    
    def test_buy_recommendation(self):
        """测试买入建议"""
        analysis_result = {
            'current_price': 10.0,
            'support_resistance': {
                'support_levels': [{'price': 9.5}],
                'resistance_levels': [{'price': 11.0}]
            },
            'trend_analysis': {'trend': '多头排列'},
            'technical_indicators': {'rsi': {'value': 45}}
        }
        prediction_result = {'prediction': '上涨', 'probability': 75}
        
        result = analyze_module.generate_recommendation(analysis_result, prediction_result)
        
        self.assertIn('买入', result['action'])
    
    def test_sell_recommendation(self):
        """测试卖出建议"""
        analysis_result = {
            'current_price': 10.0,
            'support_resistance': {
                'support_levels': [{'price': 9.5}],
                'resistance_levels': [{'price': 11.0}]
            },
            'trend_analysis': {'trend': '空头排列'},
            'technical_indicators': {'rsi': {'value': 75}}
        }
        prediction_result = {'prediction': '下跌', 'probability': 75}
        
        result = analyze_module.generate_recommendation(analysis_result, prediction_result)
        
        self.assertIn('卖出', result['action'])


if __name__ == '__main__':
    # 运行测试
    print("=" * 60)
    print("股票分析模块单元测试")
    print("=" * 60)
    
    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 添加所有测试类
    suite.addTests(loader.loadTestsFromTestCase(TestStockCodeValidation))
    suite.addTests(loader.loadTestsFromTestCase(TestStockCodeFormatting))
    suite.addTests(loader.loadTestsFromTestCase(TestCalculateChange))
    suite.addTests(loader.loadTestsFromTestCase(TestTechnicalIndicators))
    suite.addTests(loader.loadTestsFromTestCase(TestSupportResistance))
    suite.addTests(loader.loadTestsFromTestCase(TestGapDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestTrendAnalysis))
    suite.addTests(loader.loadTestsFromTestCase(TestMACDSignal))
    suite.addTests(loader.loadTestsFromTestCase(TestRSISignal))
    suite.addTests(loader.loadTestsFromTestCase(TestVolumeAnalysis))
    suite.addTests(loader.loadTestsFromTestCase(TestPrediction))
    suite.addTests(loader.loadTestsFromTestCase(TestRecommendation))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 输出总结
    print("\n" + "=" * 60)
    print(f"测试结果: {result.testsRun} 个测试, {len(result.failures)} 个失败, {len(result.errors)} 个错误")
    if result.wasSuccessful():
        print("✓ 所有测试通过!")
    else:
        print("✗ 部分测试失败")
    print("=" * 60)
