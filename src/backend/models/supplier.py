import uuid

from sqlalchemy import Column, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from src.db import Base


class Supplier(Base):
    __tablename__ = "supplier"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    name = Column(String, nullable=False)
    address_id = Column(UUID(as_uuid=True), ForeignKey("address.id"), nullable=False)
    phone_number = Column(String, nullable=False)

    address = relationship("Address", back_populates="suppliers")
    products = relationship("Product", back_populates="supplier")
