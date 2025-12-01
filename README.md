# 🛢️ 原油价格预测系统

一个基于 Streamlit 的原油价格实时监控和预测系统，使用 yfinance 获取数据，并通过机器学习模型进行价格预测。

## 功能特点

- 📊 **实时价格监控**: 获取 WTI 和布伦特原油的实时价格数据
- 📈 **历史数据可视化**: 交互式图表展示价格走势和移动平均线
- 📉 **技术指标分析**: RSI 和 MACD 技术指标
- 🔮 **价格预测**: 基于线性回归模型的未来价格预测
- 🎨 **现代化UI**: 使用 Streamlit 构建的直观用户界面

## 安装步骤

### 使用 Pipenv (推荐)

1. 安装 Pipenv (如果尚未安装):
```bash
pip install pipenv
```

2. 安装依赖:
```bash
pipenv install
```

3. 激活虚拟环境并运行应用:
```bash
pipenv shell
streamlit run app.py
```

### 使用 pip

1. 安装依赖:
```bash
pip install -r requirements.txt
```

2. 运行应用:
```bash
streamlit run app.py
```

## 部署到 Streamlit Cloud

1. 将代码推送到 GitHub 仓库
2. 访问 [Streamlit Cloud](https://streamlit.io/cloud)
3. 点击 "New app"
4. 选择你的 GitHub 仓库
5. 设置主文件路径为 `app.py`
6. 点击 "Deploy"

Streamlit Cloud 会自动检测 `requirements.txt` 并安装依赖。

## 使用说明

1. **选择原油类型**: 在侧边栏选择 WTI 原油或布伦特原油
2. **选择时间范围**: 选择要查看的历史数据时间范围
3. **设置预测天数**: 使用滑块设置要预测的未来天数（1-30天）
4. **查看图表**: 
   - 价格走势: 查看历史价格和移动平均线
   - 技术指标: 查看 RSI 和 MACD 指标
   - 价格预测: 查看基于机器学习的价格预测

## 技术栈

- **Streamlit**: Web 应用框架
- **yfinance**: 金融数据获取
- **Pandas**: 数据处理
- **NumPy**: 数值计算
- **Plotly**: 交互式图表
- **Scikit-learn**: 机器学习模型

## 注意事项

- 预测结果仅供参考，不构成投资建议
- 数据来源于 Yahoo Finance，可能存在延迟
- 预测模型使用简单的线性回归，实际应用中可能需要更复杂的模型

## 许可证

MIT License

