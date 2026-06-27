from fastapi import FastAPI, Request, Form, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import os
from dotenv import load_dotenv

from . import models, database

load_dotenv()

app = FastAPI()

# Seguridad: Hashing de contraseñas
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# Sesiones: Usar cookies firmadas (seguro y escalable)
SECRET_KEY = os.getenv("SECRET_KEY", "supersecretkey-change-in-production")
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

@app.post("/punchout/login")
async def punchout_login(
    request: Request,
    USERNAME: str = Form(...),
    PASSWORD: str = Form(...),
    HOOK_URL: str = Form(...),
    db: Session = Depends(database.get_db)
):
    user = db.query(models.User).filter(models.User.username == USERNAME).first()

    if not user or not pwd_context.verify(PASSWORD, user.hashed_password):
        return HTMLResponse(content="Autenticación fallida", status_code=401)

    # Guardar en sesión de cookie
    request.session["username"] = USERNAME
    request.session["hook_url"] = HOOK_URL
    request.session["cart"] = []

    return RedirectResponse(url="/catalog", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request=request, name="login_test.html")

def get_session_user(request: Request):
    username = request.session.get("username")
    if not username:
        return None
    return username

@app.get("/catalog", response_class=HTMLResponse)
async def catalog(request: Request, db: Session = Depends(database.get_db)):
    username = get_session_user(request)
    if not username:
        return RedirectResponse(url="/")

    products = db.query(models.Product).all()
    cart = request.session.get("cart", [])
    cart_count = sum(item["quantity"] for item in cart)

    return templates.TemplateResponse(
        request=request,
        name="catalog.html",
        context={
            "products": products,
            "username": username,
            "cart_count": cart_count
        }
    )

@app.post("/cart/add")
async def add_to_cart(
    request: Request,
    product_id: int = Form(...),
    quantity: int = Form(...),
    db: Session = Depends(database.get_db)
):
    if not get_session_user(request):
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if product:
        cart = request.session.get("cart", [])
        found = False
        for item in cart:
            if item["id"] == product_id:
                item["quantity"] += quantity
                found = True
                break

        if not found:
            cart.append({
                "id": product.id,
                "title": product.title,
                "price": product.price,
                "currency": product.currency,
                "quantity": quantity,
                "unit": product.unit,
                "ordernumber": product.ordernumber,
                "brand_ordernumber": product.brand_ordernumber,
                "customer_ordernumber": product.customer_ordernumber,
                "description": product.description
            })

        request.session["cart"] = cart # Re-asignar para disparar el guardado de la cookie

    return RedirectResponse(url="/catalog", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/cart", response_class=HTMLResponse)
async def view_cart(request: Request):
    if not get_session_user(request):
        return RedirectResponse(url="/")

    cart = request.session.get("cart", [])
    total = sum(item["price"] * item["quantity"] for item in cart)
    currency = cart[0]["currency"] if cart else "EUR"

    return templates.TemplateResponse(
        request=request,
        name="cart.html",
        context={
            "items": cart,
            "total": total,
            "currency": currency
        }
    )

@app.post("/checkout", response_class=HTMLResponse)
async def checkout(request: Request):
    cart = request.session.get("cart", [])
    hook_url = request.session.get("hook_url")

    if not cart or not hook_url:
        return RedirectResponse(url="/")

    oci_fields = {}
    for i, item in enumerate(cart, start=1):
        idx = f"[{i}]"
        oci_fields[f"NEW_ITEM-DESCRIPTION{idx}"] = item["description"]
        oci_fields[f"NEW_ITEM-QUANTITY{idx}"] = str(item["quantity"])
        oci_fields[f"NEW_ITEM-UNIT{idx}"] = "1"
        oci_fields[f"NEW_ITEM-PRICE{idx}"] = f"{item['price']:.3f}"
        oci_fields[f"NEW_ITEM-CURRENCY{idx}"] = item["currency"]
        oci_fields[f"NEW_ITEM-VENDORMAT{idx}"] = item["brand_ordernumber"]
        oci_fields[f"NEW_ITEM-EXT_PRODUCT_ID{idx}"] = item["customer_ordernumber"]
        oci_fields[f"NEW_ITEM-MANUFACTCODE{idx}"] = item["ordernumber"]

    # Limpiar carrito tras checkout
    request.session["cart"] = []

    return templates.TemplateResponse(
        request=request,
        name="checkout.html",
        context={
            "hook_url": hook_url,
            "oci_fields": oci_fields
        }
    )
