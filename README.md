# AI 化学实验平台

一个综合性的AI驱动化学实验平台，支持自主化学实验模拟、合成路径优化和工业应用价值分析。

## 🚀 功能特性

### 1. 化学实验模拟引擎
- 支持复杂多步骤化学反应模拟
- 实时计算产率和反应动力学
- 并行实验执行能力
- 实验参数优化

### 2. 合成路径优化算法
- 基于图论的反应路径搜索
- 多种优化目标（最高产率、最低成本、平衡优化）
- 支持深度优先和广度优先搜索
- 路径可视化和分析

### 3. 工业价值分析模块
- 全面的成本分析（原材料、能源、设备、人力、环境）
- 市场分析和预测
- 环境影响评估和可持续性评分
- ROI、NPV、投资回收期计算
- 综合推荐系统

### 4. 完整的API接口
- RESTful API设计
- 支持异步操作
- 实时状态查询
- 数据持久化

### 5. 用户友好界面
- 现代化Web界面
- 实时结果展示
- 响应式设计
- 支持中文界面

## 📋 技术栈

- **后端**: Python 3.8+
- **Web框架**: FastAPI
- **机器学习**: TensorFlow, Keras
- **数据处理**: NumPy, Pandas, SciPy
- **图算法**: NetworkX
- **数据库**: SQLAlchemy + SQLite
- **可视化**: Matplotlib, Plotly
- **API文档**: Swagger UI (自动生成)

## 📦 安装步骤

### 1. 克隆项目
```bash
git clone <repository-url>
cd Hackathon
```

### 2. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```

### 4. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库连接等参数
```

### 5. 启动服务
```bash
python -m chemistry_platform.api.main
```

### 6. 访问界面
- API文档: http://localhost:8000/docs
- 用户界面: http://localhost:8000/ui

## 📖 使用指南

### 快速开始

1. **创建化合物**
```python
from chemistry_platform.core import ChemicalCompound

water = ChemicalCompound(
    name="水",
    formula="H2O",
    molar_mass=18.015
)
```

2. **创建反应**
```python
from chemistry_platform.core import Reaction, ReactionStep

step = ReactionStep(
    reactants=[hydrogen, oxygen],
    products=[water],
    yield_percentage=0.95
)

reaction = Reaction(name="水合成反应")
reaction.add_step(step)
```

3. **创建并运行实验**
```python
from chemistry_platform.core import Experiment
from chemistry_platform.experiments import ExperimentEngine

engine = ExperimentEngine()
experiment = Experiment(name="水合成实验")
experiment.add_compound(hydrogen)
experiment.add_compound(oxygen)
experiment.add_reaction(reaction)

result = await engine.run_experiment(experiment)
```

4. **优化合成路径**
```python
from chemistry_platform.optimization import PathOptimizer

optimizer = PathOptimizer()
optimizer.add_compound(hydrogen)
optimizer.add_compound(oxygen)
optimizer.add_compound(water)
optimizer.add_reaction(reaction)

path = optimizer.find_optimal_path(
    start_compound=hydrogen,
    target_compound=water,
    optimization_criteria="yield"
)
```

5. **分析工业价值**
```python
from chemistry_platform.analysis import IndustrialValueAnalyzer

analyzer = IndustrialValueAnalyzer()
analysis = analyzer.analyze_experiment(experiment, {
    "market_price": 100.0,
    "market_size": 100000.0
})
```

### API使用示例

#### 创建化合物
```bash
curl -X POST http://localhost:8000/compounds \
  -H "Content-Type: application/json" \
  -d '{
    "name": "水",
    "formula": "H2O",
    "molar_mass": 18.015
  }'
```

#### 运行实验
```bash
curl -X POST http://localhost:8000/experiments/{experiment_id}/run
```

#### 优化路径
```bash
curl -X POST http://localhost:8000/optimization/path \
  -H "Content-Type: application/json" \
  -d '{
    "start_compound_id": "cmp1",
    "target_compound_id": "cmp2",
    "criteria": "yield",
    "max_depth": 5
  }'
```

#### 工业价值分析
```bash
curl -X POST http://localhost:8000/analysis/value \
  -H "Content-Type: application/json" \
  -d '{
    "experiment_id": "exp1",
    "market_data": {
      "market_price": 100.0,
      "market_size": 100000.0
    }
  }'
```

## 🧪 运行测试

```bash
pytest tests/ -v
```

查看测试覆盖率：
```bash
pytest --cov=chemistry_platform tests/
```

## 📊 项目结构

```
Hackathon/
├── chemistry_platform/          # 主包
│   ├── core/                    # 核心数据结构
│   │   ├── compound.py         # 化合物模型
│   │   ├── reaction.py         # 反应模型
│   │   ├── experiment.py       # 实验模型
│   │   └── storage.py          # 数据库存储
│   ├── experiments/             # 实验引擎
│   │   └── engine.py           # 实验执行引擎
│   ├── optimization/            # 优化模块
│   │   └── optimizer.py        # 路径优化器
│   ├── analysis/                # 分析模块
│   │   └── analyzer.py         # 价值分析器
│   ├── api/                     # API接口
│   │   └── main.py             # FastAPI应用
│   ├── models/                  # 机器学习模型
│   └── utils/                   # 工具函数
│       ├── config.py           # 配置管理
│       └── logger.py           # 日志系统
├── tests/                       # 测试用例
├── ui/                          # 用户界面
│   └── index.html              # 主界面
├── data/                        # 数据文件
├── docs/                        # 文档
├── requirements.txt             # 依赖列表
├── .env.example                 # 环境变量示例
└── README.md                    # 项目说明
```

## 🤝 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 现代快速的Web框架
- [NetworkX](https://networkx.org/) - 图论和复杂网络库
- [NumPy](https://numpy.org/) - 数值计算基础
- [Pandas](https://pandas.pydata.org/) - 数据处理和分析
- [SQLAlchemy](https://www.sqlalchemy.org/) - SQL工具包和ORM

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 发送邮件
- 创建 Pull Request

---

**享受化学实验的乐趣！** 🧪✨