from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import List
from auth import create_access_token, get_current_active_user, get_current_user
from models import User, UserCreate, Product, ProductCreate, BarterRequest, BarterRequestCreate, Token, Purchase, PurchaseCreate, Notification
import database

router = APIRouter()

# --- Token and User Authentication ---
@router.post("/token", response_model=Token, include_in_schema=False)
@router.post("/token/", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = await database.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/users/", response_model=User, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate):
    db_user = await database.get_user(user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    return await database.create_user(user)

@router.get("/users/me/", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user

# --- Product Routes ---

@router.get("/products", response_model=List[Product], include_in_schema=False)
@router.get("/products/", response_model=List[Product])
async def read_products():
    return await database.get_products()

@router.post("/products/", response_model=Product, status_code=status.HTTP_201_CREATED)
async def create_product(product: ProductCreate, current_user: User = Depends(get_current_active_user)):
    return await database.create_product(product, current_user.username)

# THE FIX: Added a second route decorator to handle requests without the trailing slash.
@router.get("/users/me/products", response_model=List[Product], include_in_schema=False)
@router.get("/users/me/products/", response_model=List[Product])
async def read_user_products(current_user: User = Depends(get_current_active_user)):
    return await database.get_products_by_owner(current_user.username)

@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: str, current_user: User = Depends(get_current_active_user)):
    product = await database.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.owner_username != current_user.username:
        raise HTTPException(status_code=403, detail="Not authorized to delete this product")
    
    deleted = await database.delete_product(product_id)
    if not deleted:
        raise HTTPException(status_code=500, detail="Could not delete product")
    return

# --- Barter Routes ---
@router.post("/barter/", response_model=BarterRequest, status_code=status.HTTP_201_CREATED)
async def create_barter_request(request: BarterRequestCreate, current_user: User = Depends(get_current_active_user)):
    product_to_get = await database.get_product(request.product_id_requested)
    if not product_to_get:
        raise HTTPException(status_code=404, detail="Product being requested not found.")
    if product_to_get.owner_username == current_user.username:
        raise HTTPException(status_code=400, detail="Cannot trade with yourself.")
    return await database.create_barter_request(request, current_user.username)

@router.get("/barter/incoming/", response_model=List[BarterRequest])
async def get_incoming_barter_requests(current_user: User = Depends(get_current_active_user)):
    return await database.get_incoming_barter_requests(current_user.username)

@router.get("/barter/outgoing", response_model=List[BarterRequest], include_in_schema=False)
@router.get("/barter/outgoing/", response_model=List[BarterRequest])
async def get_outgoing_barter_requests(current_user: User = Depends(get_current_active_user)):
    return await database.get_outgoing_barter_requests(current_user.username)

@router.post("/barter/{request_id}/accept", response_model=BarterRequest)
async def accept_barter(request_id: str, current_user: User = Depends(get_current_active_user)):
    updated = await database.update_barter_status(request_id, current_user.username, "accepted")
    if not updated:
        raise HTTPException(status_code=404, detail="Request not found or not authorized")
    await database.notify_buyer_barter_accepted(updated)
    return updated

@router.post("/barter/{request_id}/reject", response_model=BarterRequest)
async def reject_barter(request_id: str, current_user: User = Depends(get_current_active_user)):
    updated = await database.update_barter_status(request_id, current_user.username, "rejected")
    if not updated:
        raise HTTPException(status_code=404, detail="Request not found or not authorized")
    return updated

@router.post("/barter/{request_id}/address", response_model=BarterRequest)
async def submit_buyer_address(request_id: str, addr: dict, current_user: User = Depends(get_current_active_user)):
    delivery_address = addr.get("delivery_address", "").strip()
    if len(delivery_address) < 5:
        raise HTTPException(status_code=400, detail="Invalid address")
    updated = await database.set_barter_buyer_address(request_id, current_user.username, delivery_address)
    if not updated:
        raise HTTPException(status_code=404, detail="Request not found, not authorized, or not accepted yet")
    return updated

# --- Purchase Routes ---
@router.post("/purchases", response_model=Purchase, include_in_schema=False)
@router.post("/purchases/", response_model=Purchase, status_code=status.HTTP_201_CREATED)
async def create_purchase(purchase: PurchaseCreate, current_user: User = Depends(get_current_active_user)):
    created = await database.create_purchase(purchase, current_user.username)
    if not created:
        raise HTTPException(status_code=404, detail="Product not found")
    return created

@router.get("/sales", response_model=List[Purchase], include_in_schema=False)
@router.get("/sales/", response_model=List[Purchase])
async def list_sales(current_user: User = Depends(get_current_active_user)):
    return await database.get_sales_for_seller(current_user.username)

@router.get("/notifications", response_model=List[Notification], include_in_schema=False)
@router.get("/notifications/", response_model=List[Notification])
async def get_notifications(current_user: User = Depends(get_current_active_user)):
    return await database.get_notifications(current_user.username)

@router.post("/notifications/read", status_code=status.HTTP_204_NO_CONTENT, include_in_schema=False)
@router.post("/notifications/read/", status_code=status.HTTP_204_NO_CONTENT)
async def mark_notifications_read(current_user: User = Depends(get_current_active_user)):
    await database.mark_notifications_read(current_user.username)
    return

@router.get("/barter/accepted-with-address", response_model=List[BarterRequest], include_in_schema=False)
@router.get("/barter/accepted-with-address/", response_model=List[BarterRequest])
async def get_accepted_with_address(current_user: User = Depends(get_current_active_user)):
    return await database.get_accepted_barters_with_address_for_seller(current_user.username)

