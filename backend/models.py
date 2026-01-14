"""
SQLAlchemy database models
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from datetime import datetime
from database import Base

class Prediction(Base):
    """
    Prediction history table
    """
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    fighter1 = Column(String(255), index=True)
    fighter2 = Column(String(255), index=True)
    predicted_winner = Column(String(255))
    confidence = Column(Float)
    fighter1_prob = Column(Float)
    fighter2_prob = Column(Float)
    model_votes = Column(Text)  # JSON string
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<Prediction({self.fighter1} vs {self.fighter2}: {self.predicted_winner})>"

class Fighter(Base):
    """
    Fighter statistics cache
    """
    __tablename__ = "fighters"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True)
    wins = Column(Integer)
    losses = Column(Integer)
    draws = Column(Integer)
    height_cm = Column(Float, nullable=True)
    weight_kg = Column(Float, nullable=True)
    reach_cm = Column(Float, nullable=True)
    striking_accuracy = Column(Float, nullable=True)
    takedown_accuracy = Column(Float, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Fighter({self.name}: {self.wins}-{self.losses})>"

class User(Base):
    """
    User accounts (for future auth)
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), unique=True, index=True)
    email = Column(String(255), unique=True, index=True)
    full_name = Column(String(255))
    hashed_password = Column(String(255))
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<User({self.username})>"
