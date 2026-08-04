import uuid

from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from src.db import Base


class Product(Base):
    __tablename__ = "product"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    available_stock = Column(Integer, nullable=False)
    last_update_date = Column(Date, nullable=False)
    supplier_id = Column(UUID(as_uuid=True), ForeignKey("supplier.id"), nullable=False)
    image_id = Column(UUID(as_uuid=True), ForeignKey("image.id"), nullable=True)

    supplier = relationship("Supplier", back_populates="products")
    image = relationship("Image", back_populates="products")
