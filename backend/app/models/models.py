from datetime import datetime, date, time
from sqlalchemy import (
    Column, Integer, String, Text, Date, Time, DateTime,
    ForeignKey, JSON, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.db.session import Base


class HCP(Base):
    """Healthcare Professional."""
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    specialty = Column(String(120), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    interactions = relationship("Interaction", back_populates="hcp")


class Interaction(Base):
    """A logged interaction with an HCP."""
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=True)
    hcp_name = Column(String(120), nullable=True)
    interaction_type = Column(String(50), default="Meeting")
    interaction_date = Column(Date, nullable=True)
    interaction_time = Column(Time, nullable=True)
    attendees = Column(JSON, default=list)
    topics_discussed = Column(Text, nullable=True)
    sentiment = Column(
        String(20),
        CheckConstraint("sentiment IN ('Positive','Neutral','Negative')"),
        nullable=True,
    )
    outcomes = Column(Text, nullable=True)
    follow_up_actions = Column(Text, nullable=True)
    status = Column(String(20), default="draft")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
    materials = relationship("MaterialShared", back_populates="interaction", cascade="all, delete-orphan")
    samples = relationship("SampleDistributed", back_populates="interaction", cascade="all, delete-orphan")
    followups = relationship("Followup", back_populates="interaction", cascade="all, delete-orphan")
    chat_messages = relationship("ChatMessage", back_populates="interaction", cascade="all, delete-orphan")


class MaterialShared(Base):
    """A material/document shared during an interaction."""
    __tablename__ = "materials_shared"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    material_name = Column(String(200), nullable=False)

    interaction = relationship("Interaction", back_populates="materials")


class SampleDistributed(Base):
    """A drug sample distributed during an interaction."""
    __tablename__ = "samples_distributed"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    sample_name = Column(String(200), nullable=False)
    quantity = Column(Integer, default=1)

    interaction = relationship("Interaction", back_populates="samples")


class Followup(Base):
    """A follow-up action for an interaction."""
    __tablename__ = "followups"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    description = Column(String(255), nullable=False)
    due_date = Column(Date, nullable=True)
    status = Column(String(20), default="suggested")

    interaction = relationship("Interaction", back_populates="followups")


class ChatMessage(Base):
    """A chat message in an interaction session."""
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    role = Column(String(10), nullable=False)  # user | assistant
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    interaction = relationship("Interaction", back_populates="chat_messages")
