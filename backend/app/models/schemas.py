from sqlalchemy import Column, Integer, String, Float, Date
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Sale(Base):
    __tablename__ = "sales"

    sale_id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, index=True)
    product_id = Column(String, index=True)
    product_name = Column(String)
    category = Column(String, index=True)
    brand = Column(String)
    store_id = Column(String)
    region = Column(String)
    units_sold = Column(Integer)
    revenue = Column(Float)
    price = Column(Float)
    discount = Column(Float, default=0)
    promotion = Column(Integer, default=0)
    inventory = Column(Integer, default=0)