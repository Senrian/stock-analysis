#!/usr/bin/env python3
"""
集成测试脚本
测试完整的数据获取和分析流程
"""

import unittest
import os
import sys
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

import importlib.util
spec = importlib.util.spec_from_file_location("fetch_stock_data", 
    os.path.join(os.path.dirname(__file__), '..', 'scripts', 'fetch_stock_data.py'))
fetch_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch_module)

spec2 = importlib.util.spec_from_file_location("analyze_stock",
    os.path.join(os.path.dirname(__file__), '..', 'scripts', 'analyze_stock.py'))
analyze_module = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(analyze_module)


class TestIntegration(unittest.TestCase):
    """集成测试"""
    
    @classmethod
    def setUpClass(cls):
        """测试前获取数据"""
        print("\n正在获取测试数据...")
        cls.test_output_dir = '/tmp/stock_test'
        os.makedirs(cls.test_output_dir, exist_ok=True)
        
        # 获取一只股票的数据
        cls.stock_code = '000001'
        print(f"测试股票: {cls.stock_code}")
    
    def test_01_fetch_stock_data(self):
        """测试数据获取"""
        # 获取实时数据
        real_time = fetch_module.fetch_real_time_quote(self.stock_code)
        
        # 验证返回格式
        self.assertIsNotNone(real_time)
        self.assertIn('name', real_time)
        self.assertIn('current', real_time)
        self.assertIn('open', real_time)
        self.assertIn('high', real_time)
        self.assertIn('low', real_time)
        self.assertIn('pre_close', real_time)
        
        print(f"✓ 实时数据获取成功: {real_time.get('name')} - {real_time.get('current')}")
        
        # 获取历史数据
        historical = fetch_module.fetch_historical_data(self.stock_code, 30)
        
        self.assertIsNotNone(historical)
        self.assertTrue(len(historical) > 0)
        self.assertIn('date', historical[0])
        self.assertIn('close', historical[0])
        
        print(f"✓ 历史数据获取成功: {len(historical)} 条")
        
        # 保存测试数据
        self.data_file = os.path.join(self.test_output_dir, f'stock_data_{self.stock_code}.json')
        fetch_module.save_to_file(self.stock_code, real_time, historical, self.test_output_dir)
        
        self.assertTrue(os.path.exists(self.data_file))
    
    def test_02_analyze_stock(self):
        """测试股票分析"""
        # 手动设置数据文件路径
        self.data_file = os.path.join(self.test_output_dir, f'stock_data_{self.stock_code}.json')
        
        # 读取数据文件
        self.assertTrue(os.path.exists(self.data_file))
        
        result = analyze_module.perform_analysis(self.data_file)
        
        # 验证分析结果
        self.assertIsNotNone(result)
        self.assertIn('stock_code', result)
        self.assertIn('current_price', result)
        self.assertIn('technical_indicators', result)
        
        # 验证技术指标
        ti = result['technical_indicators']
        self.assertIn('ma5', ti)
        self.assertIn('ma10', ti)
        self.assertIn('ma20', ti)
        self.assertIn('macd', ti)
        self.assertIn('rsi', ti)
        
        print(f"\n✓ 技术指标计算成功:")
        print(f"  MA5: {ti.get('ma5')}")
        print(f"  MA10: {ti.get('ma10')}")
        print(f"  RSI: {ti.get('rsi', {}).get('value')}")
        
        # 验证支撑位压力位
        sr = result.get('support_resistance', {})
        self.assertIn('support_levels', sr)
        self.assertIn('resistance_levels', sr)
        
        # 验证预测和建议
        pred = result.get('prediction', {})
        self.assertIn('prediction', pred)
        
        rec = result.get('recommendation', {})
        self.assertIn('action', rec)
        self.assertIn('risk_tips', rec)
        
        print(f"\n✓ 分析完成:")
        print(f"  预测: {pred.get('prediction')} (概率: {pred.get('probability')}%)")
        print(f"  建议: {rec.get('action')}")
    
    def test_03_end_to_end(self):
        """端到端测试 - 获取另一只股票"""
        stock_code2 = '600519'  # 贵州茅台
        
        # 获取数据
        real_time = fetch_module.fetch_real_time_quote(stock_code2)
        
        if real_time:
            print(f"\n✓ 股票 {stock_code2} ({real_time.get('name')}) 数据获取成功")
            self.assertIsNotNone(real_time.get('current'))
        else:
            print(f"\n⚠ 股票 {stock_code2} 可能已停牌或数据不可用")


class TestMultipleStocks(unittest.TestCase):
    """多股票测试"""
    
    def test_fetch_multiple_a_stocks(self):
        """测试获取多只A股"""
        stocks = ['000001', '600000', '300001']
        
        for stock in stocks:
            real_time = fetch_module.fetch_real_time_quote(stock)
            if real_time:
                print(f"✓ {stock}: {real_time.get('name')} - {real_time.get('current')}")
            else:
                print(f"⚠ {stock}: 数据获取失败")


if __name__ == '__main__':
    print("=" * 60)
    print("股票分析集成测试")
    print("=" * 60)
    
    # 运行测试
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestMultipleStocks))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "=" * 60)
    if result.wasSuccessful():
        print("✓ 集成测试通过!")
    else:
        print("✗ 集成测试失败")
    print("=" * 60)
