import networkx as nx
import heapq
from typing import Dict, List, Optional, Tuple, Callable
import numpy as np
from dataclasses import dataclass, field
import uuid
from ..core.compound import ChemicalCompound
from ..core.reaction import Reaction, ReactionStep
from ..core.experiment import Experiment
from ..utils.logger import setup_logger

@dataclass
class PathNode:
    compound: ChemicalCompound
    reactions: List[Reaction] = field(default_factory=list)
    cost: float = 0.0
    yield_total: float = 1.0
    depth: int = 0
    
    def __lt__(self, other):
        return self.cost < other.cost
    
    def to_dict(self) -> Dict:
        return {
            "compound": self.compound.to_dict(),
            "reactions": [r.to_dict() for r in self.reactions],
            "cost": self.cost,
            "yield_total": self.yield_total,
            "depth": self.depth
        }

@dataclass
class PathResult:
    path: List[PathNode]
    total_cost: float
    overall_yield: float
    steps: int
    
    def to_dict(self) -> Dict:
        return {
            "path": [node.to_dict() for node in self.path],
            "total_cost": self.total_cost,
            "overall_yield": self.overall_yield,
            "steps": self.steps
        }

class PathOptimizer:
    def __init__(self):
        self.logger = setup_logger("path_optimizer")
        self.reaction_graph = nx.DiGraph()
        self.compounds: Dict[str, ChemicalCompound] = {}
        self.reactions: Dict[str, Reaction] = {}
    
    def add_compound(self, compound: ChemicalCompound):
        self.compounds[compound.id] = compound
        self.reaction_graph.add_node(compound.id, compound=compound)
    
    def add_reaction(self, reaction: Reaction):
        self.reactions[reaction.id] = reaction
        
        for step in reaction.steps:
            for reactant in step.reactants:
                for product in step.products:
                    self.reaction_graph.add_edge(
                        reactant.id,
                        product.id,
                        reaction=reaction,
                        step=step,
                        yield_=step.yield_percentage
                    )
    
    def find_optimal_path(
        self,
        start_compound: ChemicalCompound,
        target_compound: ChemicalCompound,
        max_depth: int = 10,
        optimization_criteria: str = "yield"
    ) -> Optional[PathResult]:
        if optimization_criteria == "yield":
            return self._find_max_yield_path(start_compound, target_compound, max_depth)
        elif optimization_criteria == "cost":
            return self._find_min_cost_path(start_compound, target_compound, max_depth)
        elif optimization_criteria == "balanced":
            return self._find_balanced_path(start_compound, target_compound, max_depth)
        else:
            raise ValueError(f"Unknown optimization criteria: {optimization_criteria}")
    
    def _find_max_yield_path(
        self,
        start: ChemicalCompound,
        target: ChemicalCompound,
        max_depth: int
    ) -> Optional[PathResult]:
        queue = []
        visited = {}
        
        initial_node = PathNode(
            compound=start,
            cost=-1.0,
            yield_total=1.0,
            depth=0
        )
        
        heapq.heappush(queue, initial_node)
        visited[start.id] = -1.0
        
        best_path = None
        best_yield = 0.0
        
        while queue:
            current = heapq.heappop(queue)
            
            if current.compound.id == target.id:
                if current.yield_total > best_yield:
                    best_yield = current.yield_total
                    best_path = current
                continue
            
            if current.depth >= max_depth:
                continue
            
            if current.compound.id in visited and visited[current.compound.id] > current.cost:
                continue
            
            for neighbor in self.reaction_graph.neighbors(current.compound.id):
                edge_data = self.reaction_graph.get_edge_data(current.compound.id, neighbor)
                step = edge_data["step"]
                reaction = edge_data["reaction"]
                
                new_yield = current.yield_total * step.yield_percentage
                new_cost = -new_yield
                new_depth = current.depth + 1
                
                neighbor_compound = self.reaction_graph.nodes[neighbor]["compound"]
                
                new_node = PathNode(
                    compound=neighbor_compound,
                    reactions=current.reactions + [reaction],
                    cost=new_cost,
                    yield_total=new_yield,
                    depth=new_depth
                )
                
                if neighbor not in visited or new_cost < visited[neighbor]:
                    visited[neighbor] = new_cost
                    heapq.heappush(queue, new_node)
        
        if best_path:
            return PathResult(
                path=[best_path],
                total_cost=-best_path.cost,
                overall_yield=best_path.yield_total,
                steps=best_path.depth
            )
        
        return None
    
    def _find_min_cost_path(
        self,
        start: ChemicalCompound,
        target: ChemicalCompound,
        max_depth: int
    ) -> Optional[PathResult]:
        queue = []
        visited = {}
        
        initial_node = PathNode(
            compound=start,
            cost=0.0,
            yield_total=1.0,
            depth=0
        )
        
        heapq.heappush(queue, initial_node)
        visited[start.id] = 0.0
        
        while queue:
            current = heapq.heappop(queue)
            
            if current.compound.id == target.id:
                return PathResult(
                    path=[current],
                    total_cost=current.cost,
                    overall_yield=current.yield_total,
                    steps=current.depth
                )
            
            if current.depth >= max_depth:
                continue
            
            if current.compound.id in visited and visited[current.compound.id] < current.cost:
                continue
            
            for neighbor in self.reaction_graph.neighbors(current.compound.id):
                edge_data = self.reaction_graph.get_edge_data(current.compound.id, neighbor)
                step = edge_data["step"]
                
                energy_cost = abs(step.energy_change)
                time_cost = 1.0 / step.reaction_rate if step.reaction_rate > 0 else float('inf')
                new_cost = current.cost + energy_cost + time_cost
                new_yield = current.yield_total * step.yield_percentage
                new_depth = current.depth + 1
                
                neighbor_compound = self.reaction_graph.nodes[neighbor]["compound"]
                
                new_node = PathNode(
                    compound=neighbor_compound,
                    reactions=current.reactions + [edge_data["reaction"]],
                    cost=new_cost,
                    yield_total=new_yield,
                    depth=new_depth
                )
                
                if neighbor not in visited or new_cost < visited[neighbor]:
                    visited[neighbor] = new_cost
                    heapq.heappush(queue, new_node)
        
        return None
    
    def _find_balanced_path(
        self,
        start: ChemicalCompound,
        target: ChemicalCompound,
        max_depth: int
    ) -> Optional[PathResult]:
        queue = []
        visited = {}
        
        initial_node = PathNode(
            compound=start,
            cost=0.0,
            yield_total=1.0,
            depth=0
        )
        
        heapq.heappush(queue, initial_node)
        visited[start.id] = 0.0
        
        best_path = None
        best_score = float('inf')
        
        while queue:
            current = heapq.heappop(queue)
            
            if current.compound.id == target.id:
                score = current.cost / (current.yield_total + 0.001)
                if score < best_score:
                    best_score = score
                    best_path = current
                continue
            
            if current.depth >= max_depth:
                continue
            
            if current.compound.id in visited and visited[current.compound.id] < current.cost:
                continue
            
            for neighbor in self.reaction_graph.neighbors(current.compound.id):
                edge_data = self.reaction_graph.get_edge_data(current.compound.id, neighbor)
                step = edge_data["step"]
                
                energy_cost = abs(step.energy_change)
                time_cost = 1.0 / step.reaction_rate if step.reaction_rate > 0 else float('inf')
                new_cost = current.cost + energy_cost + time_cost
                new_yield = current.yield_total * step.yield_percentage
                new_depth = current.depth + 1
                
                neighbor_compound = self.reaction_graph.nodes[neighbor]["compound"]
                
                new_node = PathNode(
                    compound=neighbor_compound,
                    reactions=current.reactions + [edge_data["reaction"]],
                    cost=new_cost,
                    yield_total=new_yield,
                    depth=new_depth
                )
                
                if neighbor not in visited or new_cost < visited[neighbor]:
                    visited[neighbor] = new_cost
                    heapq.heappush(queue, new_node)
        
        if best_path:
            return PathResult(
                path=[best_path],
                total_cost=best_path.cost,
                overall_yield=best_path.yield_total,
                steps=best_path.depth
            )
        
        return None
    
    def generate_experiment_from_path(
        self,
        path_result: PathResult,
        experiment_name: str = "Optimized Experiment"
    ) -> Experiment:
        reactions = []
        for node in path_result.path:
            reactions.extend(node.reactions)
        
        experiment = Experiment(
            name=experiment_name,
            reactions=reactions
        )
        
        return experiment
    
    def get_statistics(self) -> Dict:
        return {
            "compounds_count": len(self.compounds),
            "reactions_count": len(self.reactions),
            "nodes_count": self.reaction_graph.number_of_nodes(),
            "edges_count": self.reaction_graph.number_of_edges()
        }