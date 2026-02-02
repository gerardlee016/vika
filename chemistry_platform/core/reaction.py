from dataclasses import dataclass, field
from typing import Dict, List, Optional
import uuid
import numpy as np
from .compound import ChemicalCompound

@dataclass
class ReactionStep:
    reactants: List[ChemicalCompound]
    products: List[ChemicalCompound]
    stoichiometry: Dict[str, float] = field(default_factory=dict)
    conditions: Dict[str, float] = field(default_factory=dict)
    catalysts: List[ChemicalCompound] = field(default_factory=list)
    yield_percentage: float = 1.0
    reaction_rate: float = 1.0
    energy_change: float = 0.0
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    
    def calculate_theoretical_yield(
        self, 
        reactant_amounts: Dict[str, float]
    ) -> Dict[str, float]:
        limiting_reactant = None
        max_moles = float('inf')
        
        for compound in self.reactants:
            if compound.id in reactant_amounts:
                moles = reactant_amounts[compound.id]
                stoich = self.stoichiometry.get(compound.id, 1.0)
                available = moles / stoich
                if available < max_moles:
                    max_moles = available
                    limiting_reactant = compound
        
        yields = {}
        for product in self.products:
            stoich = self.stoichiometry.get(product.id, 1.0)
            theoretical = max_moles * stoich
            actual = theoretical * self.yield_percentage
            yields[product.id] = actual
        
        return yields
    
    def simulate_reaction(
        self, 
        reactant_amounts: Dict[str, float]
    ) -> Dict[str, float]:
        return self.calculate_theoretical_yield(reactant_amounts)
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "reactants": [r.to_dict() for r in self.reactants],
            "products": [p.to_dict() for p in self.products],
            "stoichiometry": self.stoichiometry,
            "conditions": self.conditions,
            "catalysts": [c.to_dict() for c in self.catalysts],
            "yield_percentage": self.yield_percentage,
            "reaction_rate": self.reaction_rate,
            "energy_change": self.energy_change
        }

@dataclass
class Reaction:
    name: str
    steps: List[ReactionStep] = field(default_factory=list)
    description: str = ""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    
    def add_step(self, step: ReactionStep):
        self.steps.append(step)
    
    def simulate_full_reaction(
        self, 
        initial_amounts: Dict[str, float]
    ) -> Dict[str, float]:
        current_amounts = initial_amounts.copy()
        intermediate_products = {}
        
        for i, step in enumerate(self.steps):
            step_yields = step.simulate_reaction(current_amounts)
            
            for comp_id, amount in step_yields.items():
                if comp_id in intermediate_products:
                    intermediate_products[comp_id] += amount
                else:
                    intermediate_products[comp_id] = amount
            
            current_amounts = step_yields
        
        return intermediate_products
    
    def calculate_overall_yield(self) -> float:
        overall = 1.0
        for step in self.steps:
            overall *= step.yield_percentage
        return overall
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "steps": [s.to_dict() for s in self.steps],
            "overall_yield": self.calculate_overall_yield()
        }
    
    def __str__(self) -> str:
        return f"Reaction: {self.name} ({len(self.steps)} steps)"