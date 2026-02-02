from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, List, Optional
import asyncio
import uuid
from ..core.experiment import Experiment, ExperimentResult
from ..core.compound import ChemicalCompound
from ..core.reaction import Reaction, ReactionStep
from ..experiments.engine import ExperimentEngine
from ..optimization.optimizer import PathOptimizer, PathResult
from ..analysis.analyzer import IndustrialValueAnalyzer, ValueAnalysisResult
from ..utils.logger import setup_logger
from ..utils.config import config

app = FastAPI(
    title="AI Chemistry Experiment Platform API",
    description="A platform for autonomous chemical experiment simulation, synthesis path optimization, and industrial value analysis",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger = setup_logger("api")
experiment_engine = ExperimentEngine()
path_optimizer = PathOptimizer()
value_analyzer = IndustrialValueAnalyzer()

class CompoundCreate(BaseModel):
    name: str
    formula: str
    molar_mass: float
    properties: Optional[Dict[str, float]] = {}
    safety_info: Optional[Dict[str, str]] = {}

class ReactionStepCreate(BaseModel):
    reactant_ids: List[str]
    product_ids: List[str]
    stoichiometry: Optional[Dict[str, float]] = {}
    conditions: Optional[Dict[str, float]] = {}
    catalyst_ids: Optional[List[str]] = []
    yield_percentage: float = 1.0
    reaction_rate: float = 1.0
    energy_change: float = 0.0

class ReactionCreate(BaseModel):
    name: str
    steps: List[ReactionStepCreate]
    description: Optional[str] = ""

class ExperimentCreate(BaseModel):
    name: str
    reaction_ids: List[str]
    initial_compound_ids: List[str]
    target_compound_id: Optional[str] = None
    parameters: Optional[Dict] = {}

class OptimizationRequest(BaseModel):
    start_compound_id: str
    target_compound_id: str
    max_depth: int = 10
    criteria: str = "yield"

class MarketData(BaseModel):
    market_price: float = 100.0
    market_size: float = 100000.0
    growth_rate: float = 0.05
    competitive_landscape: str = "moderate"
    demand_forecast: float = 10000.0

class AnalysisRequest(BaseModel):
    experiment_id: str
    market_data: Optional[MarketData] = None

compound_store: Dict[str, ChemicalCompound] = {}
reaction_store: Dict[str, Reaction] = {}
experiment_store: Dict[str, Experiment] = {}

@app.get("/")
async def root():
    return {
        "message": "AI Chemistry Experiment Platform API",
        "version": "1.0.0",
        "endpoints": [
            "/compounds",
            "/reactions",
            "/experiments",
            "/optimization",
            "/analysis"
        ]
    }

@app.post("/compounds", response_model=Dict)
async def create_compound(compound: CompoundCreate):
    try:
        chemical_compound = ChemicalCompound(
            name=compound.name,
            formula=compound.formula,
            molar_mass=compound.molar_mass,
            properties=compound.properties,
            safety_info=compound.safety_info
        )
        
        compound_store[chemical_compound.id] = chemical_compound
        path_optimizer.add_compound(chemical_compound)
        
        logger.info(f"Created compound: {chemical_compound.name}")
        
        return {
            "success": True,
            "compound": chemical_compound.to_dict()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/compounds", response_model=Dict)
async def get_compounds():
    return {
        "success": True,
        "compounds": [c.to_dict() for c in compound_store.values()]
    }

@app.get("/compounds/{compound_id}", response_model=Dict)
async def get_compound(compound_id: str):
    if compound_id not in compound_store:
        raise HTTPException(status_code=404, detail="Compound not found")
    
    return {
        "success": True,
        "compound": compound_store[compound_id].to_dict()
    }

@app.post("/reactions", response_model=Dict)
async def create_reaction(reaction: ReactionCreate):
    try:
        steps = []
        for step_data in reaction.steps:
            reactants = [compound_store[id] for id in step_data.reactant_ids if id in compound_store]
            products = [compound_store[id] for id in step_data.product_ids if id in compound_store]
            catalysts = [compound_store[id] for id in step_data.catalyst_ids if id in compound_store]
            
            step = ReactionStep(
                reactants=reactants,
                products=products,
                stoichiometry=step_data.stoichiometry,
                conditions=step_data.conditions,
                catalysts=catalysts,
                yield_percentage=step_data.yield_percentage,
                reaction_rate=step_data.reaction_rate,
                energy_change=step_data.energy_change
            )
            steps.append(step)
        
        chemical_reaction = Reaction(
            name=reaction.name,
            steps=steps,
            description=reaction.description
        )
        
        reaction_store[chemical_reaction.id] = chemical_reaction
        path_optimizer.add_reaction(chemical_reaction)
        
        logger.info(f"Created reaction: {chemical_reaction.name}")
        
        return {
            "success": True,
            "reaction": chemical_reaction.to_dict()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/reactions", response_model=Dict)
async def get_reactions():
    return {
        "success": True,
        "reactions": [r.to_dict() for r in reaction_store.values()]
    }

@app.post("/experiments", response_model=Dict)
async def create_experiment(experiment: ExperimentCreate):
    try:
        reactions = [reaction_store[id] for id in experiment.reaction_ids if id in reaction_store]
        initial_compounds = [compound_store[id] for id in experiment.initial_compound_ids if id in compound_store]
        target_compound = compound_store.get(experiment.target_compound_id) if experiment.target_compound_id else None
        
        exp = Experiment(
            name=experiment.name,
            reactions=reactions,
            initial_compounds=initial_compounds,
            target_compound=target_compound,
            parameters=experiment.parameters
        )
        
        experiment_store[exp.id] = exp
        
        logger.info(f"Created experiment: {exp.name}")
        
        return {
            "success": True,
            "experiment": exp.to_dict()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/experiments/{experiment_id}/run", response_model=Dict)
async def run_experiment(experiment_id: str, background_tasks: BackgroundTasks):
    if experiment_id not in experiment_store:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    experiment = experiment_store[experiment_id]
    
    async def run_and_store():
        result = await experiment_engine.run_experiment(experiment)
        return result
    
    result = await run_and_store()
    
    return {
        "success": result.success,
        "experiment_id": experiment_id,
        "result": result.to_dict()
    }

@app.get("/experiments/{experiment_id}/status", response_model=Dict)
async def get_experiment_status(experiment_id: str):
    if experiment_id not in experiment_store:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    experiment = experiment_store[experiment_id]
    
    return {
        "success": True,
        "experiment_id": experiment_id,
        "status": experiment.status.name,
        "result": experiment.result.to_dict() if experiment.result else None
    }

@app.post("/optimization/path", response_model=Dict)
async def optimize_path(request: OptimizationRequest):
    try:
        if request.start_compound_id not in compound_store:
            raise HTTPException(status_code=404, detail="Start compound not found")
        
        if request.target_compound_id not in compound_store:
            raise HTTPException(status_code=404, detail="Target compound not found")
        
        start = compound_store[request.start_compound_id]
        target = compound_store[request.target_compound_id]
        
        result = path_optimizer.find_optimal_path(
            start,
            target,
            max_depth=request.max_depth,
            optimization_criteria=request.criteria
        )
        
        if not result:
            return {
                "success": False,
                "message": "No optimal path found"
            }
        
        return {
            "success": True,
            "path": result.to_dict()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/analysis/value", response_model=Dict)
async def analyze_value(request: AnalysisRequest):
    try:
        if request.experiment_id not in experiment_store:
            raise HTTPException(status_code=404, detail="Experiment not found")
        
        experiment = experiment_store[request.experiment_id]
        market_data_dict = request.market_data.dict() if request.market_data else None
        
        result = value_analyzer.analyze_experiment(experiment, market_data_dict)
        
        return {
            "success": True,
            "analysis": result.to_dict()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/statistics", response_model=Dict)
async def get_statistics():
    return {
        "success": True,
        "compounds_count": len(compound_store),
        "reactions_count": len(reaction_store),
        "experiments_count": len(experiment_store),
        "optimizer_stats": path_optimizer.get_statistics()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=config.api_host,
        port=config.api_port
    )