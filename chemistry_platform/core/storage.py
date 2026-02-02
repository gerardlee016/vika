from sqlalchemy import create_engine, Column, String, Float, Integer, Text, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from typing import Dict, List, Optional
import json
from ..utils.config import config

Base = declarative_base()

class CompoundModel(Base):
    __tablename__ = 'compounds'
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    formula = Column(String, nullable=False)
    molar_mass = Column(Float, nullable=False)
    properties = Column(JSON, default=dict)
    safety_info = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ReactionModel(Base):
    __tablename__ = 'reactions'
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    steps = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ExperimentModel(Base):
    __tablename__ = 'experiments'
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    status = Column(String, default='PENDING')
    reactions = Column(JSON, default=list)
    initial_compounds = Column(JSON, default=list)
    target_compound = Column(JSON)
    parameters = Column(JSON, default=dict)
    result = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime)

class AnalysisResultModel(Base):
    __tablename__ = 'analysis_results'
    
    id = Column(String, primary_key=True)
    experiment_id = Column(String, nullable=False)
    cost_analysis = Column(JSON)
    market_analysis = Column(JSON)
    environmental_impact = Column(JSON)
    profit_margin = Column(Float)
    roi = Column(Float)
    npv = Column(Float)
    payback_period = Column(Float)
    overall_score = Column(Float)
    recommendation = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

class Database:
    def __init__(self, database_url: Optional[str] = None):
        self.database_url = database_url or config.database_url
        self.engine = create_engine(self.database_url, connect_args={"check_same_thread": False})
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.create_tables()
    
    def create_tables(self):
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self):
        return self.SessionLocal()
    
    def save_compound(self, compound: Dict):
        session = self.get_session()
        try:
            db_compound = CompoundModel(
                id=compound['id'],
                name=compound['name'],
                formula=compound['formula'],
                molar_mass=compound['molar_mass'],
                properties=compound.get('properties', {}),
                safety_info=compound.get('safety_info', {})
            )
            session.add(db_compound)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_compound(self, compound_id: str) -> Optional[Dict]:
        session = self.get_session()
        try:
            compound = session.query(CompoundModel).filter(CompoundModel.id == compound_id).first()
            if compound:
                return {
                    'id': compound.id,
                    'name': compound.name,
                    'formula': compound.formula,
                    'molar_mass': compound.molar_mass,
                    'properties': compound.properties,
                    'safety_info': compound.safety_info
                }
            return None
        finally:
            session.close()
    
    def get_all_compounds(self) -> List[Dict]:
        session = self.get_session()
        try:
            compounds = session.query(CompoundModel).all()
            return [{
                'id': c.id,
                'name': c.name,
                'formula': c.formula,
                'molar_mass': c.molar_mass,
                'properties': c.properties,
                'safety_info': c.safety_info
            } for c in compounds]
        finally:
            session.close()
    
    def save_reaction(self, reaction: Dict):
        session = self.get_session()
        try:
            db_reaction = ReactionModel(
                id=reaction['id'],
                name=reaction['name'],
                description=reaction.get('description', ''),
                steps=reaction.get('steps', [])
            )
            session.add(db_reaction)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_reaction(self, reaction_id: str) -> Optional[Dict]:
        session = self.get_session()
        try:
            reaction = session.query(ReactionModel).filter(ReactionModel.id == reaction_id).first()
            if reaction:
                return {
                    'id': reaction.id,
                    'name': reaction.name,
                    'description': reaction.description,
                    'steps': reaction.steps
                }
            return None
        finally:
            session.close()
    
    def get_all_reactions(self) -> List[Dict]:
        session = self.get_session()
        try:
            reactions = session.query(ReactionModel).all()
            return [{
                'id': r.id,
                'name': r.name,
                'description': r.description,
                'steps': r.steps
            } for r in reactions]
        finally:
            session.close()
    
    def save_experiment(self, experiment: Dict):
        session = self.get_session()
        try:
            db_experiment = ExperimentModel(
                id=experiment['id'],
                name=experiment['name'],
                status=experiment.get('status', 'PENDING'),
                reactions=experiment.get('reactions', []),
                initial_compounds=experiment.get('initial_compounds', []),
                target_compound=experiment.get('target_compound'),
                parameters=experiment.get('parameters', {}),
                result=experiment.get('result')
            )
            session.add(db_experiment)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def update_experiment(self, experiment_id: str, updates: Dict):
        session = self.get_session()
        try:
            experiment = session.query(ExperimentModel).filter(ExperimentModel.id == experiment_id).first()
            if experiment:
                for key, value in updates.items():
                    setattr(experiment, key, value)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_experiment(self, experiment_id: str) -> Optional[Dict]:
        session = self.get_session()
        try:
            experiment = session.query(ExperimentModel).filter(ExperimentModel.id == experiment_id).first()
            if experiment:
                return {
                    'id': experiment.id,
                    'name': experiment.name,
                    'status': experiment.status,
                    'reactions': experiment.reactions,
                    'initial_compounds': experiment.initial_compounds,
                    'target_compound': experiment.target_compound,
                    'parameters': experiment.parameters,
                    'result': experiment.result
                }
            return None
        finally:
            session.close()
    
    def get_all_experiments(self) -> List[Dict]:
        session = self.get_session()
        try:
            experiments = session.query(ExperimentModel).all()
            return [{
                'id': e.id,
                'name': e.name,
                'status': e.status,
                'reactions': e.reactions,
                'initial_compounds': e.initial_compounds,
                'target_compound': e.target_compound,
                'parameters': e.parameters,
                'result': e.result
            } for e in experiments]
        finally:
            session.close()
    
    def save_analysis_result(self, analysis: Dict):
        session = self.get_session()
        try:
            db_analysis = AnalysisResultModel(
                id=analysis['id'],
                experiment_id=analysis['experiment_id'],
                cost_analysis=analysis.get('cost_analysis'),
                market_analysis=analysis.get('market_analysis'),
                environmental_impact=analysis.get('environmental_impact'),
                profit_margin=analysis.get('profit_margin'),
                roi=analysis.get('roi'),
                npv=analysis.get('npv'),
                payback_period=analysis.get('payback_period'),
                overall_score=analysis.get('overall_score'),
                recommendation=analysis.get('recommendation')
            )
            session.add(db_analysis)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_analysis_result(self, experiment_id: str) -> Optional[Dict]:
        session = self.get_session()
        try:
            analysis = session.query(AnalysisResultModel).filter(
                AnalysisResultModel.experiment_id == experiment_id
            ).order_by(AnalysisResultModel.created_at.desc()).first()
            if analysis:
                return {
                    'id': analysis.id,
                    'experiment_id': analysis.experiment_id,
                    'cost_analysis': analysis.cost_analysis,
                    'market_analysis': analysis.market_analysis,
                    'environmental_impact': analysis.environmental_impact,
                    'profit_margin': analysis.profit_margin,
                    'roi': analysis.roi,
                    'npv': analysis.npv,
                    'payback_period': analysis.payback_period,
                    'overall_score': analysis.overall_score,
                    'recommendation': analysis.recommendation
                }
            return None
        finally:
            session.close()

db = Database()