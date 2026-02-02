from typing import Dict, List, Optional, Tuple
import numpy as np
from dataclasses import dataclass, field
from datetime import datetime
from ..core.experiment import Experiment, ExperimentResult
from ..core.reaction import Reaction
from ..core.compound import ChemicalCompound
from ..utils.logger import setup_logger

@dataclass
class CostAnalysis:
    raw_material_cost: float = 0.0
    energy_cost: float = 0.0
    equipment_cost: float = 0.0
    labor_cost: float = 0.0
    environmental_cost: float = 0.0
    total_cost: float = 0.0
    
    def calculate_total(self):
        self.total_cost = (
            self.raw_material_cost +
            self.energy_cost +
            self.equipment_cost +
            self.labor_cost +
            self.environmental_cost
        )
        return self.total_cost
    
    def to_dict(self) -> Dict:
        return {
            "raw_material_cost": self.raw_material_cost,
            "energy_cost": self.energy_cost,
            "equipment_cost": self.equipment_cost,
            "labor_cost": self.labor_cost,
            "environmental_cost": self.environmental_cost,
            "total_cost": self.total_cost
        }

@dataclass
class MarketAnalysis:
    market_price: float = 0.0
    market_size: float = 0.0
    growth_rate: float = 0.0
    competitive_landscape: str = ""
    demand_forecast: float = 0.0
    
    def to_dict(self) -> Dict:
        return {
            "market_price": self.market_price,
            "market_size": self.market_size,
            "growth_rate": self.growth_rate,
            "competitive_landscape": self.competitive_landscape,
            "demand_forecast": self.demand_forecast
        }

@dataclass
class EnvironmentalImpact:
    carbon_footprint: float = 0.0
    water_usage: float = 0.0
    waste_generation: float = 0.0
    safety_risk: float = 0.0
    sustainability_score: float = 0.0
    
    def calculate_sustainability(self) -> float:
        self.sustainability_score = 100 - (
            self.carbon_footprint * 0.3 +
            self.water_usage * 0.2 +
            self.waste_generation * 0.3 +
            self.safety_risk * 0.2
        )
        return max(0, min(100, self.sustainability_score))
    
    def to_dict(self) -> Dict:
        return {
            "carbon_footprint": self.carbon_footprint,
            "water_usage": self.water_usage,
            "waste_generation": self.waste_generation,
            "safety_risk": self.safety_risk,
            "sustainability_score": self.sustainability_score
        }

@dataclass
class ValueAnalysisResult:
    experiment_id: str
    cost_analysis: CostAnalysis
    market_analysis: MarketAnalysis
    environmental_impact: EnvironmentalImpact
    profit_margin: float = 0.0
    roi: float = 0.0
    npv: float = 0.0
    payback_period: float = 0.0
    overall_score: float = 0.0
    recommendation: str = ""
    
    def to_dict(self) -> Dict:
        return {
            "experiment_id": self.experiment_id,
            "cost_analysis": self.cost_analysis.to_dict(),
            "market_analysis": self.market_analysis.to_dict(),
            "environmental_impact": self.environmental_impact.to_dict(),
            "profit_margin": self.profit_margin,
            "roi": self.roi,
            "npv": self.npv,
            "payback_period": self.payback_period,
            "overall_score": self.overall_score,
            "recommendation": self.recommendation
        }

class IndustrialValueAnalyzer:
    def __init__(self):
        self.logger = setup_logger("value_analyzer")
        self.material_prices: Dict[str, float] = {}
        self.energy_price_per_kwh: float = 0.15
        self.labor_rate_per_hour: float = 50.0
    
    def set_material_price(self, compound_id: str, price: float):
        self.material_prices[compound_id] = price
    
    def set_energy_price(self, price_per_kwh: float):
        self.energy_price_per_kwh = price_per_kwh
    
    def analyze_experiment(
        self,
        experiment: Experiment,
        market_data: Optional[Dict] = None
    ) -> ValueAnalysisResult:
        self.logger.info(f"Analyzing experiment: {experiment.name}")
        
        cost_analysis = self._calculate_costs(experiment)
        market_analysis = self._analyze_market(experiment, market_data)
        environmental_impact = self._calculate_environmental_impact(experiment)
        
        profit_margin = self._calculate_profit_margin(cost_analysis, market_analysis)
        roi = self._calculate_roi(cost_analysis, market_analysis)
        npv = self._calculate_npv(cost_analysis, market_analysis)
        payback_period = self._calculate_payback_period(cost_analysis, market_analysis)
        overall_score = self._calculate_overall_score(
            profit_margin, roi, environmental_impact
        )
        recommendation = self._generate_recommendation(overall_score)
        
        return ValueAnalysisResult(
            experiment_id=experiment.id,
            cost_analysis=cost_analysis,
            market_analysis=market_analysis,
            environmental_impact=environmental_impact,
            profit_margin=profit_margin,
            roi=roi,
            npv=npv,
            payback_period=payback_period,
            overall_score=overall_score,
            recommendation=recommendation
        )
    
    def _calculate_costs(self, experiment: Experiment) -> CostAnalysis:
        cost_analysis = CostAnalysis()
        
        for compound in experiment.initial_compounds:
            price = self.material_prices.get(compound.id, 10.0)
            amount = experiment.parameters.get(f"amount_{compound.id}", 1.0)
            cost_analysis.raw_material_cost += price * amount
        
        for reaction in experiment.reactions:
            for step in reaction.steps:
                energy_change = abs(step.energy_change)
                cost_analysis.energy_cost += energy_change * self.energy_price_per_kwh
        
        cost_analysis.equipment_cost = len(experiment.reactions) * 1000.0
        cost_analysis.labor_cost = len(experiment.reactions) * 2 * self.labor_rate_per_hour
        cost_analysis.environmental_cost = len(experiment.reactions) * 100.0
        
        cost_analysis.calculate_total()
        
        return cost_analysis
    
    def _analyze_market(
        self,
        experiment: Experiment,
        market_data: Optional[Dict]
    ) -> MarketAnalysis:
        market_analysis = MarketAnalysis()
        
        if market_data:
            market_analysis.market_price = market_data.get("market_price", 100.0)
            market_analysis.market_size = market_data.get("market_size", 100000.0)
            market_analysis.growth_rate = market_data.get("growth_rate", 0.05)
            market_analysis.competitive_landscape = market_data.get("competitive_landscape", "moderate")
            market_analysis.demand_forecast = market_data.get("demand_forecast", 10000.0)
        else:
            market_analysis.market_price = 100.0
            market_analysis.market_size = 100000.0
            market_analysis.growth_rate = 0.05
            market_analysis.competitive_landscape = "moderate"
            market_analysis.demand_forecast = 10000.0
        
        return market_analysis
    
    def _calculate_environmental_impact(self, experiment: Experiment) -> EnvironmentalImpact:
        impact = EnvironmentalImpact()
        
        for reaction in experiment.reactions:
            for step in reaction.steps:
                impact.carbon_footprint += abs(step.energy_change) * 0.1
                impact.water_usage += len(step.reactants) * 10.0
                impact.waste_generation += len(step.products) * 5.0
                
                for reactant in step.reactants:
                    if reactant.safety_info.get("hazard_level", "") == "high":
                        impact.safety_risk += 10.0
        
        impact.calculate_sustainability()
        
        return impact
    
    def _calculate_profit_margin(
        self,
        cost_analysis: CostAnalysis,
        market_analysis: MarketAnalysis
    ) -> float:
        if market_analysis.market_price <= 0:
            return 0.0
        
        cost_per_unit = cost_analysis.total_cost
        profit_per_unit = market_analysis.market_price - cost_per_unit
        
        if profit_per_unit <= 0:
            return 0.0
        
        return (profit_per_unit / market_analysis.market_price) * 100
    
    def _calculate_roi(
        self,
        cost_analysis: CostAnalysis,
        market_analysis: MarketAnalysis
    ) -> float:
        if cost_analysis.total_cost <= 0:
            return 0.0
        
        revenue = market_analysis.market_price * market_analysis.demand_forecast
        profit = revenue - cost_analysis.total_cost
        
        return (profit / cost_analysis.total_cost) * 100
    
    def _calculate_npv(
        self,
        cost_analysis: CostAnalysis,
        market_analysis: MarketAnalysis
    ) -> float:
        discount_rate = 0.1
        years = 5
        
        initial_investment = cost_analysis.total_cost
        annual_cash_flow = market_analysis.market_price * market_analysis.demand_forecast
        
        npv = -initial_investment
        for year in range(1, years + 1):
            npv += annual_cash_flow / ((1 + discount_rate) ** year)
        
        return npv
    
    def _calculate_payback_period(
        self,
        cost_analysis: CostAnalysis,
        market_analysis: MarketAnalysis
    ) -> float:
        annual_cash_flow = market_analysis.market_price * market_analysis.demand_forecast
        
        if annual_cash_flow <= 0:
            return float('inf')
        
        return cost_analysis.total_cost / annual_cash_flow
    
    def _calculate_overall_score(
        self,
        profit_margin: float,
        roi: float,
        environmental_impact: EnvironmentalImpact
    ) -> float:
        profit_score = min(profit_margin / 50, 1.0) * 30
        roi_score = min(roi / 100, 1.0) * 30
        sustainability_score = environmental_impact.sustainability_score / 100 * 40
        
        return profit_score + roi_score + sustainability_score
    
    def _generate_recommendation(self, overall_score: float) -> str:
        if overall_score >= 80:
            return "Highly recommended for industrial implementation"
        elif overall_score >= 60:
            return "Recommended with minor improvements"
        elif overall_score >= 40:
            return "Consider with significant optimization"
        else:
            return "Not recommended for industrial use"
    
    def compare_experiments(
        self,
        experiments: List[Experiment]
    ) -> List[ValueAnalysisResult]:
        results = []
        for experiment in experiments:
            result = self.analyze_experiment(experiment)
            results.append(result)
        
        results.sort(key=lambda x: x.overall_score, reverse=True)
        
        return results