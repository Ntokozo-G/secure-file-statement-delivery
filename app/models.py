import uuid
from sqlalchemy import Column, String, Date, DateTime
from app.database import Base


class Statement(Base):
    __tablename__ = "statements"

    id = Column(String, primary_key=True, default=lambda: uuid.uuid4().hex)
    customer_id = Column(String, nullable=False, index=True)
    original_filename = Column(String, nullable=False)
    stored_filename = Column(String, nullable=False, unique=True)