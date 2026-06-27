from sqlalchemy import Column, Integer, String, Float, Boolean, Text
from .database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    ordernumber = Column(String, index=True)
    brand = Column(String)
    brand_ordernumber = Column(String)
    customer_ordernumber = Column(String)
    title = Column(String)
    category = Column(String)
    description = Column(Text)
    description_long = Column(Text)
    price = Column(Float)
    currency = Column(String, default="EUR")
    tax_rate = Column(Float)
    purchase_unit = Column(Integer)
    reference_unit = Column(Integer)
    unit = Column(String)
    unit_name = Column(String)
    packaging_unit = Column(String)
    weight = Column(Float)
    shipping_time = Column(Integer)
    active = Column(Boolean, default=True)
    image_url = Column(String)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
