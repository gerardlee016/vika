from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable
import uuid
import time
from enum import Enum, auto
from .compound import ChemicalCompound
from .reaction import Reaction

class ExperimentStatus(Enum):
    PENDING = auto()
    RUNNING = auto()
    COMPLETED = auto()
    FAILED = auto()
    CANCELLED = auto()

@dataclass
class ExperimentResult:
    experiment_id: str
    success: bool
    results: Dict = field(default_factory=dict)
    metrics: Dict = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    duration_seconds: float = 0.0
    timestamp: float = field(default_factory=time.time)
    
    def to_dict(self) -> Dict:
        return {
            "experiment_id": self.experiment_id,
            "success": self.success,
            "results": self.results,
            "metrics": self.metrics,
            "errors": self.errors,
            "duration_seconds": self.duration_seconds,
            "timestamp": self.timestamp
        }

@dataclass
class Experiment:
    name: str
    reactions: List[Reaction] = field(default_factory=list)
    initial_compounds: List[ChemicalCompound] = field(default_factory=list)
    target_compound: Optional[ChemicalCompound] = None
    parameters: Dict = field(default_factory=dict)
    callbacks: List[Callable] = field(default_factory=list)
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    status: ExperimentStatus = ExperimentStatus.PENDING
    result: Optional[ExperimentResult] = None
    
    def add_reaction(self, reaction: Reaction):
        self.reactions.append(reaction)
    
    def add_compound(self, compound: ChemicalCompound):
        self.initial_compounds.append(compound)
    
    def set_target(self, compound: ChemicalCompound):
        self.target_compound = compound
    
    def add_callback(self, callback: Callable):
        self.callbacks.append(callback)
    
    def run_callbacks(self, event: str, data: Dict):
        for callback in self.callbacks:
            try:
                callback(event, data)
            except Exception as e:
                pass
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "status": self.status.name,
            "reactions": [r.to_dict() for r in self.reactions],
            "initial_compounds": [c.to_dict() for c in self.initial_compounds],
            "target_compound": self.target_compound.to_dict() if self.target_compound else None,
            "parameters": self.parameters,
            "result": self.result.to_dict() if self.result else None
        }
    
    def __str__(self) -> str:
        return f"Experiment: {self.name} ({self.status.name})"