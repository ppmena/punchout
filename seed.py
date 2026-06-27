import pandas as pd
import os
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import Base, Product, User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# Crear tablas
Base.metadata.create_all(bind=engine)

def seed_data(file_path=None):
    db = SessionLocal()

    # Crear usuario de ejemplo
    if not db.query(User).filter(User.username == "cliente1").first():
        hashed_password = pwd_context.hash("password123")
        user = User(username="cliente1", hashed_password=hashed_password)
        db.add(user)
        db.commit()

    if file_path and os.path.exists(file_path):
        print(f"Cargando datos desde {file_path}...")
        try:
            df = pd.read_excel(file_path)
            # Mapeo de columnas basado en el ejemplo del usuario
            for _, row in df.iterrows():
                p_data = {
                    "ordernumber": str(row.get("ordernumber", "")),
                    "brand": str(row.get("brand", "")),
                    "brand_ordernumber": str(row.get("brand_ordernumber", "")),
                    "customer_ordernumber": str(row.get("customer_ordernumber", "")),
                    "title": str(row.get("title", "")),
                    "category": str(row.get("category", "")),
                    "description": str(row.get("description", "")),
                    "description_long": str(row.get("description_long", "")),
                    "price": float(row.get("price", 0)),
                    "currency": str(row.get("currency", "EUR")),
                    "tax_rate": float(row.get("tax_rate", 21)),
                    "purchase_unit": int(row.get("purchase_unit", 1)),
                    "unit": str(row.get("unit", "Ud.")),
                    "image_url": str(row.get("image_url", ""))
                }

                if not db.query(Product).filter(Product.ordernumber == p_data["ordernumber"]).first():
                    product = Product(**p_data)
                    db.add(product)
            db.commit()
            print("Importación finalizada con éxito.")
        except Exception as e:
            print(f"Error al procesar el Excel: {e}")
    else:
        # Datos de respaldo (hardcoded)
        print("No se encontró el archivo Excel. Usando datos de ejemplo hardcoded.")
        sample_products = [
            {
                "ordernumber": "11000000068",
                "brand": "DESA",
                "brand_ordernumber": "12000102",
                "customer_ordernumber": "1038392",
                "title": "TACO UNIVERSAL NY-F 10x50",
                "description": "TACO UNIVERSAL NY-F 10x50 12000102 (100 unidades)",
                "price": 0.027,
                "currency": "EUR",
                "unit": "Ud.",
                "image_url": "https://m.media-amazon.com/images/I/51X122MjNHL._AC_SL1000_.jpg"
            }
        ]
        for p_data in sample_products:
            if not db.query(Product).filter(Product.ordernumber == p_data["ordernumber"]).first():
                product = Product(**p_data)
                db.add(product)
        db.commit()

    db.close()

if __name__ == "__main__":
    # Intentar cargar el archivo adjunto si existe
    excel_path = "/tmp/file_attachments/articulos.xlsx" # Ruta hipotética
    seed_data(excel_path)
