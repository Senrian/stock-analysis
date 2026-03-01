# 股票技术分析工具

A股股票技术分析工具，支持实时行情获取、技术指标计算、支撑压力位分析、缺口识别和走势预测。

## 功能特性

- 📊 **实时行情** - 获取股票实时价格、涨跌幅、成交量等
- 📈 **技术指标** - MA均线、MACD、RSI、布林带、KDJ
- 🎯 **支撑压力位** - 自动识别支撑位和压力位
- 🔥 **缺口分析** - 识别向上/向下缺口及支撑压力作用
- 🔮 **走势预测** - 基于技术指标预测未来走势
- 💡 **操作建议** - 智能生成买入/卖出/观望建议

## 安装

```bash
# 安装依赖
pip install requests numpy pandas
```

## 使用方法

### 命令行使用

```bash
# 获取股票数据
python scripts/fetch_stock_data.py --stock_code 000001 --days 30

# 技术分析
python scripts/analyze_stock.py --data_file stock_data_000001.json
```

### 参数说明

**fetch_stock_data.py:**
- `--stock_code`: 股票代码 (如 000001, sh600000, AAPL)
- `--days`: 获取历史数据天数 (默认30天)
- `--output`: 输出目录 (默认当前目录)

**analyze_stock.py:**
- `--data_file`: 股票数据文件路径
- `--output`: 分析结果输出路径 (可选)

## 测试

```bash
# 单元测试
python scripts/test_stock_analysis.py

# 集成测试
python scripts/test_integration.py
```

## 股票代码格式

| 市场 | 示例 | 说明 |
|------|------|------|
| A股 | 000001 | 6位数字，0/3开头为深市，6开头为沪市 |
| A股(带前缀) | sh600000, sz000001 | 带交易所前缀 |
| 港股 | 00700.HK | 数字.市场 |
| 美股 | AAPL | 字母代码 |

## 技术指标说明

- **MA均线**: 5/10/20/60日移动平均线，判断趋势
- **MACD**: 指数平滑异同移动平均线，判断买卖点
- **RSI**: 相对强弱指标，超买超卖参考
- **布林带**: 价格波动范围参考
- **KDJ**: 随机指标，判断超买超卖

## 注意事项

⚠️ 股票市场有风险，投资需谨慎
- 本工具仅供技术分析参考，不构成投资建议
- 实时数据可能存在延迟，请以实际交易为准
- 建议结合基本面和市场环境综合判断

## 项目结构

```
stock-analysis/
├── SKILL.md                    # Skill定义文档
├── requirements.txt             # Python依赖
├── README.md                   # 项目说明
├── scripts/
│   ├── fetch_stock_data.py     # 数据获取脚本
│   ├── analyze_stock.py        # 技术分析脚本
│   ├── test_stock_analysis.py  # 单元测试
│   └── test_integration.py     # 集成测试
├── references/
│   └── stock_code_format.md     # 股票代码格式参考
└── assets/                     # 资源文件
```

## License

MIT License
