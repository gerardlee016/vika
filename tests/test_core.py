import pytest
import asyncio
from chemistry_platform.core import ChemicalCompound, Reaction, ReactionStep, Experiment
from chemistry_platform.experiments import ExperimentEngine
from chemistry_platform.optimization import PathOptimizer
from chemistry_platform.analysis import IndustrialValueAnalyzer

class TestChemicalCompound:
    def test_create_compound(self):
        compound = ChemicalCompound(
            name="Water",
            formula="H2O",
            molar_mass=18.015
        )
        assert compound.name == "Water"
        assert compound.formula == "H2O"
        assert compound.molar_mass == 18.015
    
    def test_moles_calculation(self):
        compound = ChemicalCompound(
            name="Water",
            formula="H2O",
            molar_mass=18.015
        )
        moles = compound.get_moles(18.015)
        assert moles == pytest.approx(1.0)
    
    def test_mass_calculation(self):
        compound = ChemicalCompound(
            name="Water",
            formula="H2O",
            molar_mass=18.015
        )
        mass = compound.get_mass(2.0)
        assert mass == pytest.approx(36.03)
    
    def test_add_property(self):
        compound = ChemicalCompound(
            name="Water",
            formula="H2O",
            molar_mass=18.015
        )
        compound.add_property("boiling_point", 100.0)
        assert compound.properties["boiling_point"] == 100.0
    
    def test_add_safety_info(self):
        compound = ChemicalCompound(
            name="Water",
            formula="H2O",
            molar_mass=18.015
        )
        compound.add_safety_info("hazard_level", "low")
        assert compound.safety_info["hazard_level"] == "low"

class TestReactionStep:
    def test_create_reaction_step(self):
        reactant = ChemicalCompound("Hydrogen", "H2", 2.016)
        product = ChemicalCompound("Water", "H2O", 18.015)
        
        step = ReactionStep(
            reactants=[reactant],
            products=[product],
            yield_percentage=0.95
        )
        
        assert len(step.reactants) == 1
        assert len(step.products) == 1
        assert step.yield_percentage == 0.95
    
    def test_calculate_yield(self):
        reactant = ChemicalCompound("Hydrogen", "H2", 2.016)
        product = ChemicalCompound("Water", "H2O", 18.015)
        
        step = ReactionStep(
            reactants=[reactant],
            products=[product],
            stoichiometry={reactant.id: 2, product.id: 2},
            yield_percentage=0.90
        )
        
        reactant_amounts = {reactant.id: 4.0}
        yields = step.calculate_theoretical_yield(reactant_amounts)
        
        assert product.id in yields
        assert yields[product.id] == pytest.approx(3.6)

class TestReaction:
    def test_create_reaction(self):
        reaction = Reaction(name="Water Formation")
        assert reaction.name == "Water Formation"
        assert len(reaction.steps) == 0
    
    def test_add_step(self):
        reactant = ChemicalCompound("Hydrogen", "H2", 2.016)
        product = ChemicalCompound("Water", "H2O", 18.015)
        
        step = ReactionStep(
            reactants=[reactant],
            products=[product]
        )
        
        reaction = Reaction(name="Water Formation")
        reaction.add_step(step)
        
        assert len(reaction.steps) == 1
    
    def test_calculate_overall_yield(self):
        reactant = ChemicalCompound("Hydrogen", "H2", 2.016)
        product = ChemicalCompound("Water", "H2O", 18.015)
        
        step1 = ReactionStep(
            reactants=[reactant],
            products=[product],
            yield_percentage=0.90
        )
        step2 = ReactionStep(
            reactants=[product],
            products=[product],
            yield_percentage=0.80
        )
        
        reaction = Reaction(name="Two-step Process")
        reaction.add_step(step1)
        reaction.add_step(step2)
        
        overall = reaction.calculate_overall_yield()
        assert overall == pytest.approx(0.72)

class TestExperiment:
    def test_create_experiment(self):
        experiment = Experiment(name="Test Experiment")
        assert experiment.name == "Test Experiment"
    
    def test_add_compound(self):
        compound = ChemicalCompound("Water", "H2O", 18.015)
        experiment = Experiment(name="Test Experiment")
        experiment.add_compound(compound)
        
        assert len(experiment.initial_compounds) == 1
    
    def test_set_target(self):
        target = ChemicalCompound("Ethanol", "C2H5OH", 46.07)
        experiment = Experiment(name="Test Experiment")
        experiment.set_target(target)
        
        assert experiment.target_compound == target

class TestExperimentEngine:
    @pytest.mark.asyncio
    async def test_run_experiment(self):
        engine = ExperimentEngine()
        
        compound = ChemicalCompound("Water", "H2O", 18.015)
        experiment = Experiment(name="Simple Experiment")
        experiment.add_compound(compound)
        
        result = await engine.run_experiment(experiment)
        
        assert result.success
        assert result.experiment_id == experiment.id
    
    @pytest.mark.asyncio
    async def test_run_batch_experiments(self):
        engine = ExperimentEngine()
        
        experiments = []
        for i in range(3):
            experiment = Experiment(name=f"Experiment {i}")
            experiments.append(experiment)
        
        results = await engine.run_batch_experiments(experiments)
        
        assert len(results) == 3
        for result in results:
            assert result.success

class TestPathOptimizer:
    def test_create_optimizer(self):
        optimizer = PathOptimizer()
        assert optimizer is not None
    
    def test_add_compound(self):
        optimizer = PathOptimizer()
        compound = ChemicalCompound("Water", "H2O", 18.015)
        optimizer.add_compound(compound)
        
        stats = optimizer.get_statistics()
        assert stats["compounds_count"] == 1

class TestIndustrialValueAnalyzer:
    def test_create_analyzer(self):
        analyzer = IndustrialValueAnalyzer()
        assert analyzer is not None
    
    def test_set_material_price(self):
        analyzer = IndustrialValueAnalyzer()
        analyzer.set_material_price("cmp1", 100.0)
        assert analyzer.material_prices["cmp1"] == 100.0
    
    def test_analyze_experiment(self):
        analyzer = IndustrialValueAnalyzer()
        
        compound = ChemicalCompound("Water", "H2O", 18.015)
        experiment = Experiment(name="Test Analysis")
        experiment.add_compound(compound)
        
        result = analyzer.analyze_experiment(experiment)
        
        assert result is not None
        assert result.experiment_id == experiment.id
        assert hasattr(result, 'cost_analysis')
        assert hasattr(result, 'market_analysis')
        assert hasattr(result, 'environmental_impact')