from dataclasses import dataclass, field
from typing import Dict, List, Optional
import uuid

@dataclass
class ChemicalCompound:
    name: str
    formula: str
    molar_mass: float
    properties: Dict[str, float] = field(default_factory=dict)
    safety_info: Dict[str, str] = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    
    def __post_init__(self):
        self.validate_formula()
    
    def validate_formula(self):
        if not self.formula:
            raise ValueError("Chemical formula cannot be empty")
    
    def get_moles(self, mass: float) -> float:
        return mass / self.molar_mass
    
    def get_mass(self, moles: float) -> float:
        return moles * self.molar_mass
    
    def add_property(self, key: str, value: float):
        self.properties[key] = value
    
    def add_safety_info(self, key: str, value: str):
        self.safety_info[key] = value
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "formula": self.formula,
            "molar_mass": self.molar_mass,
            "properties": self.properties,
            "safety_info": self.safety_info
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ChemicalCompound':
        return cls(
            id=data.get("id", str(uuid.uuid4())[:8]),
            name=data["name"],
            formula=data["formula"],
            molar_mass=data["molar_mass"],
            properties=data.get("properties", {}),
            safety_info=data.get("safety_info", {})
        )
    
    def __str__(self) -> str:
        return f"{self.name} ({self.formula})"
    
    def __hash__(self) -> int:
        return hash(self.id)