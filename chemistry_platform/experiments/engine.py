import asyncio
import time
from typing import Dict, List, Optional, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
from ..core.experiment import Experiment, ExperimentResult, ExperimentStatus
from ..core.reaction import Reaction, ReactionStep
from ..core.compound import ChemicalCompound
from ..utils.logger import setup_logger
from ..utils.config import config

class ExperimentEngine:
    def __init__(self, max_workers: int = None):
        self.logger = setup_logger("experiment_engine")
        self.max_workers = max_workers or config.max_parallel_experiments
        self.executor = ThreadPoolExecutor(max_workers=self.max_workers)
        self.running_experiments: Dict[str, Experiment] = {}
        self.cache: Dict[str, any] = {}
    
    async def run_experiment(
        self, 
        experiment: Experiment,
        callback: Optional[Callable] = None
    ) -> ExperimentResult:
        experiment.status = ExperimentStatus.RUNNING
        self.running_experiments[experiment.id] = experiment
        
        start_time = time.time()
        
        try:
            self.logger.info(f"Starting experiment: {experiment.name}")
            
            result = await self._execute_experiment(experiment)
            
            result.duration_seconds = time.time() - start_time
            experiment.result = result
            experiment.status = ExperimentStatus.COMPLETED
            
            self.logger.info(f"Experiment completed: {experiment.name}")
            
            if callback:
                callback("completed", experiment.to_dict())
            
            return result
            
        except Exception as e:
            error_msg = f"Experiment failed: {str(e)}"
            self.logger.error(error_msg)
            
            result = ExperimentResult(
                experiment_id=experiment.id,
                success=False,
                errors=[error_msg]
            )
            result.duration_seconds = time.time() - start_time
            experiment.result = result
            experiment.status = ExperimentStatus.FAILED
            
            if callback:
                callback("failed", {"experiment_id": experiment.id, "error": error_msg})
            
            return result
        
        finally:
            if experiment.id in self.running_experiments:
                del self.running_experiments[experiment.id]
    
    async def _execute_experiment(self, experiment: Experiment) -> ExperimentResult:
        results = {}
        metrics = {}
        
        initial_amounts = {}
        for compound in experiment.initial_compounds:
            initial_amounts[compound.id] = experiment.parameters.get(
                f"amount_{compound.id}", 1.0
            )
        
        for reaction in experiment.reactions:
            reaction_result = reaction.simulate_full_reaction(initial_amounts)
            results[reaction.id] = reaction_result
            
            overall_yield = reaction.calculate_overall_yield()
            metrics[f"yield_{reaction.id}"] = overall_yield
            
            initial_amounts = reaction_result
        
        target_yield = 0.0
        if experiment.target_compound and experiment.target_compound.id in initial_amounts:
            target_yield = initial_amounts[experiment.target_compound.id]
            metrics["target_yield"] = target_yield
        
        metrics["total_steps"] = sum(len(r.steps) for r in experiment.reactions)
        metrics["total_reactions"] = len(experiment.reactions)
        
        return ExperimentResult(
            experiment_id=experiment.id,
            success=True,
            results=results,
            metrics=metrics
        )
    
    async def run_batch_experiments(
        self, 
        experiments: List[Experiment]
    ) -> List[ExperimentResult]:
        tasks = []
        for experiment in experiments:
            task = self.run_experiment(experiment)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        return results
    
    def optimize_parameters(
        self, 
        experiment: Experiment,
        parameter_ranges: Dict[str, List[float]],
        objective: Callable = None
    ) -> Dict:
        if objective is None:
            objective = self._default_objective
        
        best_score = -float('inf')
        best_params = {}
        best_result = None
        
        for params in self._generate_parameter_combinations(parameter_ranges):
            experiment.parameters.update(params)
            
            result = asyncio.run(self.run_experiment(experiment))
            
            score = objective(result)
            
            if score > best_score:
                best_score = score
                best_params = params.copy()
                best_result = result
        
        return {
            "best_parameters": best_params,
            "best_score": best_score,
            "best_result": best_result
        }
    
    def _default_objective(self, result: ExperimentResult) -> float:
        if "target_yield" in result.metrics:
            return result.metrics["target_yield"]
        return 0.0
    
    def _generate_parameter_combinations(self, ranges: Dict) -> List[Dict]:
        from itertools import product
        
        keys = list(ranges.keys())
        values = [ranges[key] for key in keys]
        
        combinations = []
        for combo in product(*values):
            combinations.append(dict(zip(keys, combo)))
        
        return combinations
    
    def get_experiment_status(self, experiment_id: str) -> Optional[ExperimentStatus]:
        if experiment_id in self.running_experiments:
            return self.running_experiments[experiment_id].status
        return None
    
    def cancel_experiment(self, experiment_id: str) -> bool:
        if experiment_id in self.running_experiments:
            experiment = self.running_experiments[experiment_id]
            experiment.status = ExperimentStatus.CANCELLED
            return True
        return False
    
    def close(self):
        self.executor.shutdown(wait=True)
        self.logger.info("Experiment engine closed")