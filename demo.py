#!/usr/bin/env python3
"""
AI 化学实验平台 - 演示脚本

这个脚本展示了平台的核心功能：
1. 创建化合物和反应
2. 运行实验模拟
3. 优化合成路径
4. 分析工业价值
"""

import asyncio
from chemistry_platform.core import ChemicalCompound, Reaction, ReactionStep, Experiment
from chemistry_platform.experiments import ExperimentEngine
from chemistry_platform.optimization import PathOptimizer
from chemistry_platform.analysis import IndustrialValueAnalyzer
from chemistry_platform.utils.logger import setup_logger

async def main():
    logger = setup_logger("demo")
    
    logger.info("=" * 60)
    logger.info("🧪 AI 化学实验平台演示")
    logger.info("=" * 60)
    
    # 1. 创建化合物
    logger.info("\n📝 步骤1: 创建化合物")
    
    hydrogen = ChemicalCompound(
        name="氢气",
        formula="H2",
        molar_mass=2.016
    )
    hydrogen.add_property("boiling_point", -252.87)
    hydrogen.add_safety_info("hazard_level", "high")
    logger.info(f"创建化合物: {hydrogen}")
    
    oxygen = ChemicalCompound(
        name="氧气",
        formula="O2",
        molar_mass=31.999
    )
    oxygen.add_property("boiling_point", -183.0)
    logger.info(f"创建化合物: {oxygen}")
    
    water = ChemicalCompound(
        name="水",
        formula="H2O",
        molar_mass=18.015
    )
    water.add_property("boiling_point", 100.0)
    water.add_property("density", 1.0)
    logger.info(f"创建化合物: {water}")
    
    ethanol = ChemicalCompound(
        name="乙醇",
        formula="C2H5OH",
        molar_mass=46.07
    )
    ethanol.add_property("boiling_point", 78.37)
    logger.info(f"创建化合物: {ethanol}")
    
    # 2. 创建反应
    logger.info("\n⚗️ 步骤2: 创建化学反应")
    
    water_formation_step = ReactionStep(
        reactants=[hydrogen, oxygen],
        products=[water],
        stoichiometry={hydrogen.id: 2, oxygen.id: 1, water.id: 2},
        yield_percentage=0.95,
        reaction_rate=0.8,
        energy_change=-285.83
    )
    
    water_formation = Reaction(
        name="水合成反应",
        description="氢气和氧气反应生成水的放热反应"
    )
    water_formation.add_step(water_formation_step)
    logger.info(f"创建反应: {water_formation}")
    
    # 3. 创建并运行实验
    logger.info("\n🔬 步骤3: 运行化学实验")
    
    engine = ExperimentEngine()
    
    experiment = Experiment(
        name="水合成实验演示",
        description="从氢气和氧气合成水的实验"
    )
    experiment.add_compound(hydrogen)
    experiment.add_compound(oxygen)
    experiment.add_reaction(water_formation)
    experiment.set_target(water)
    
    experiment.parameters = {
        f"amount_{hydrogen.id}": 4.0,
        f"amount_{oxygen.id}": 2.0
    }
    
    logger.info(f"\n开始实验: {experiment.name}")
    logger.info(f"初始化合物: {[c.name for c in experiment.initial_compounds]}")
    logger.info(f"目标化合物: {experiment.target_compound.name}")
    
    result = await engine.run_experiment(experiment)
    
    if result.success:
        logger.info(f"\n✅ 实验成功完成!")
        logger.info(f"实验ID: {result.experiment_id}")
        logger.info(f"持续时间: {result.duration_seconds:.2f}秒")
        logger.info(f"\n📊 实验结果:")
        for key, value in result.metrics.items():
            logger.info(f"  {key}: {value}")
        
        if "target_yield" in result.metrics:
            logger.info(f"\n🎯 目标产物产率: {result.metrics['target_yield']:.4f} mol")
    else:
        logger.error(f"\n❌ 实验失败: {result.errors}")
    
    # 4. 优化合成路径
    logger.info("\n✨ 步骤4: 优化合成路径")
    
    optimizer = PathOptimizer()
    optimizer.add_compound(hydrogen)
    optimizer.add_compound(oxygen)
    optimizer.add_compound(water)
    optimizer.add_compound(ethanol)
    optimizer.add_reaction(water_formation)
    
    # 创建更多反应用于路径优化演示
    combustion_step = ReactionStep(
        reactants=[ethanol, oxygen],
        products=[water],
        yield_percentage=0.90,
        reaction_rate=0.6
    )
    
    combustion = Reaction(
        name="乙醇燃烧反应",
        description="乙醇燃烧生成水和二氧化碳"
    )
    combustion.add_step(combustion_step)
    optimizer.add_reaction(combustion)
    
    logger.info(f"\n优化器统计: {optimizer.get_statistics()}")
    
    path_result = optimizer.find_optimal_path(
        start_compound=hydrogen,
        target_compound=water,
        max_depth=5,
        optimization_criteria="yield"
    )
    
    if path_result:
        logger.info(f"\n✅ 找到最优路径!")
        logger.info(f"总费用: {path_result.total_cost:.4f}")
        logger.info(f"总产率: {path_result.overall_yield:.4f}")
        logger.info(f"步骤数: {path_result.steps}")
    else:
        logger.warning("\n⚠️  未找到可行路径")
    
    # 5. 工业价值分析
    logger.info("\n💰 步骤5: 工业价值分析")
    
    analyzer = IndustrialValueAnalyzer()
    analyzer.set_material_price(hydrogen.id, 10.0)
    analyzer.set_material_price(oxygen.id, 5.0)
    analyzer.set_material_price(water.id, 2.0)
    
    market_data = {
        "market_price": 100.0,
        "market_size": 100000.0,
        "growth_rate": 0.08,
        "competitive_landscape": "moderate",
        "demand_forecast": 15000.0
    }
    
    analysis_result = analyzer.analyze_experiment(experiment, market_data)
    
    logger.info(f"\n📈 分析结果:")
    logger.info(f"实验ID: {analysis_result.experiment_id}")
    logger.info(f"\n💰 成本分析:")
    logger.info(f"  原材料成本: ${analysis_result.cost_analysis.raw_material_cost:.2f}")
    logger.info(f"  能源成本: ${analysis_result.cost_analysis.energy_cost:.2f}")
    logger.info(f"  设备成本: ${analysis_result.cost_analysis.equipment_cost:.2f}")
    logger.info(f"  人力成本: ${analysis_result.cost_analysis.labor_cost:.2f}")
    logger.info(f"  环境成本: ${analysis_result.cost_analysis.environmental_cost:.2f}")
    logger.info(f"  总成本: ${analysis_result.cost_analysis.total_cost:.2f}")
    
    logger.info(f"\n🌍 市场分析:")
    logger.info(f"  市场价格: ${analysis_result.market_analysis.market_price:.2f}")
    logger.info(f"  市场规模: ${analysis_result.market_analysis.market_size:.2f}")
    logger.info(f"  增长率: {analysis_result.market_analysis.growth_rate*100:.2f}%")
    
    logger.info(f"\n♻️  环境影响:")
    logger.info(f"  碳足迹: {analysis_result.environmental_impact.carbon_footprint:.2f} kg CO2")
    logger.info(f"  水使用量: {analysis_result.environmental_impact.water_usage:.2f} L")
    logger.info(f"  废物产生: {analysis_result.environmental_impact.waste_generation:.2f} kg")
    logger.info(f"  安全风险: {analysis_result.environmental_impact.safety_risk:.2f}")
    logger.info(f"  可持续性评分: {analysis_result.environmental_impact.sustainability_score:.2f}/100")
    
    logger.info(f"\n📊 财务指标:")
    logger.info(f"  利润率: {analysis_result.profit_margin:.2f}%")
    logger.info(f"  投资回报率: {analysis_result.roi:.2f}%")
    logger.info(f"  净现值: ${analysis_result.npv:.2f}")
    logger.info(f"  投资回收期: {analysis_result.payback_period:.2f}年")
    
    logger.info(f"\n🏆 综合评分: {analysis_result.overall_score:.2f}/100")
    logger.info(f"💡 建议: {analysis_result.recommendation}")
    
    logger.info("\n" + "=" * 60)
    logger.info("🎉 演示完成!")
    logger.info("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())