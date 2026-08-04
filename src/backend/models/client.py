import uuid

from sqlalchemy import Column, Date, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from src.db import Base


class Client(Base):
    __tablename__ = "client"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    client_name = Column(String, nullable=False)
    client_surname = Column(String, nullable=False)
    birthday = Column(Date, nullable=False)
    gender = Column(String, nullable=False)
    registration_date = Column(Date, nullable=False)
    address_id = Column(UUID(as_uuid=True), ForeignKey("address.id"), nullable=False)

    address = relationship("Address", back_populates="clients")
