import uuid

from sqlalchemy import Column, LargeBinary
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from src.db import Base


class Image(Base):
    __tablename__ = "image"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    image = Column(LargeBinary, nullable=False)

    products = relationship("Product", back_populates="image")
