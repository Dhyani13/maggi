from motor.motor_asyncio import AsyncIOMotorClient
from models import UserCreate, UserInDB, Product, ProductCreate, BarterRequest, BarterRequestCreate, Purchase, PurchaseCreate, Notification
from bson import ObjectId
from config import config
import certifi # Import the certifi library

# --- Database Client Setup ---
# This new setup uses certifi to provide the necessary SSL certificates,
# which is a robust way to solve connection issues with MongoDB Atlas.
ca = certifi.where()
client = AsyncIOMotorClient(config.MONGO_URI, tlsCAFile=ca)

db = client[config.DB_NAME]

# --- Collections ---
users_collection = db.get_collection("users")
products_collection = db.get_collection("products")
barter_collection = db.get_collection("barter_requests")
purchase_collection = db.get_collection("purchases")
notifications_collection = db.get_collection("notifications")


# --- Database Functions ---

async def get_user(username: str):
    user = await users_collection.find_one({"username": username})
    if user:
        return UserInDB(**user)

async def create_user(user_data: UserCreate):
    # Import locally to break the circular import loop
    from auth import get_password_hash
    hashed_password = get_password_hash(user_data.password)
    user_in_db = UserInDB(username=user_data.username, hashed_password=hashed_password)
    # Use the model_dump() method for compatibility with modern Pydantic
    new_user = await users_collection.insert_one(user_in_db.model_dump(exclude={"id"}))
    created_user = await users_collection.find_one({"_id": new_user.inserted_id})
    return created_user

async def authenticate_user(username: str, password: str):
    # Import locally to break the circular import loop
    from auth import verify_password
    user = await get_user(username)
    if not user or not verify_password(password, user.hashed_password):
        return False
    return user

async def get_products():
    return [Product(**p) async for p in products_collection.find()]

async def get_product(product_id: str):
    try:
        oid = ObjectId(product_id)
    except Exception:
        return None
    product = await products_collection.find_one({"_id": oid})
    if product:
        return Product(**product)

async def get_products_by_owner(username: str):
    return [Product(**p) async for p in products_collection.find({"owner_username": username})]

async def create_product(product_data: ProductCreate, owner_username: str):
    product_doc = product_data.model_dump()
    product_doc["owner_username"] = owner_username
    new_product = await products_collection.insert_one(product_doc)
    created_product = await products_collection.find_one({"_id": new_product.inserted_id})
    return created_product

async def create_barter_request(request_data: BarterRequestCreate, requester_username: str):
    product_requested = await get_product(request_data.product_id_requested)
    responder_username = product_requested.owner_username
    request_doc = request_data.model_dump()
    request_doc.update({
        "requester_username": requester_username,
        "responder_username": responder_username
    })
    new_request = await barter_collection.insert_one(request_doc)
    created_request = await barter_collection.find_one({"_id": new_request.inserted_id})
    return created_request

async def get_incoming_barter_requests(username: str):
    return [BarterRequest(**r) async for r in barter_collection.find({"responder_username": username, "status": "pending"})]

async def get_outgoing_barter_requests(username: str):
    return [BarterRequest(**r) async for r in barter_collection.find({"requester_username": username}).sort("_id", -1)]

async def get_accepted_barters_with_address_for_seller(username: str):
    cursor = barter_collection.find({
        "responder_username": username,
        "status": "accepted",
        "buyer_address": {"$exists": True, "$ne": None}
    }).sort("_id", -1)
    return [BarterRequest(**r) async for r in cursor]


# --- Purchase Functions ---
async def create_purchase(purchase_data: PurchaseCreate, buyer_username: str):
    try:
        product = await get_product(purchase_data.product_id)
        if not product:
            return None
        purchase_doc = {
            "product_id": str(product.id),
            "product_name": product.name,
            "price": product.price,
            "buyer_username": buyer_username,
            "seller_username": product.owner_username,
            "delivery_address": purchase_data.delivery_address,
            "status": "new",
            "created_at": __import__("datetime").datetime.utcnow().isoformat() + "Z",
        }
        result = await purchase_collection.insert_one(purchase_doc)
        created = await purchase_collection.find_one({"_id": result.inserted_id})
        # Create a notification for the seller
        await notifications_collection.insert_one({
            "recipient_username": product.owner_username,
            "seller_username": product.owner_username,
            "buyer_username": buyer_username,
            "product_name": product.name,
            "product_id": str(product.id),
            "created_at": purchase_doc["created_at"],
            "read": False,
            "type": "purchase",
        })
        return created
    except Exception:
        return None

async def get_sales_for_seller(seller_username: str):
    return [Purchase(**p) async for p in purchase_collection.find({"seller_username": seller_username}).sort("_id", -1)]

async def get_notifications(username: str):
    return [Notification(**n) async for n in notifications_collection.find({"recipient_username": username, "read": False}).sort("_id", -1)]

async def mark_notifications_read(username: str):
    await notifications_collection.update_many({"recipient_username": username, "read": False}, {"$set": {"read": True}})
    return True

# --- Barter update helpers ---
async def update_barter_status(request_id: str, username: str, new_status: str):
    try:
        oid = ObjectId(request_id)
    except Exception:
        return None
    req = await barter_collection.find_one({"_id": oid})
    if not req:
        return None
    # Only the responder (owner of requested product) can accept/reject
    if req.get("responder_username") != username:
        return None
    await barter_collection.update_one({"_id": oid}, {"$set": {"status": new_status}})
    updated = await barter_collection.find_one({"_id": oid})
    return updated

async def set_barter_buyer_address(request_id: str, username: str, address: str):
    try:
        oid = ObjectId(request_id)
    except Exception:
        return None
    req = await barter_collection.find_one({"_id": oid})
    if not req:
        return None
    # Only the requester provides address once accepted
    if req.get("requester_username") != username:
        return None
    if req.get("status") != "accepted":
        return None
    await barter_collection.update_one({"_id": oid}, {"$set": {"buyer_address": address}})
    updated = await barter_collection.find_one({"_id": oid})
    return updated

async def notify_buyer_barter_accepted(req_doc: dict):
    now = __import__("datetime").datetime.utcnow().isoformat() + "Z"
    await notifications_collection.insert_one({
        "recipient_username": req_doc.get("requester_username"),
        "buyer_username": req_doc.get("requester_username"),
        "seller_username": req_doc.get("responder_username"),
        "product_name": "barter request accepted",
        "product_id": req_doc.get("product_id_requested", ""),
        "created_at": now,
        "read": False,
        "type": "barter_accepted",
    })

async def delete_product(product_id: str) -> bool:
    """Delete a product by id. Returns True if a document was deleted."""
    try:
        oid = ObjectId(product_id)
    except Exception:
        return False
    result = await products_collection.delete_one({"_id": oid})
    return result.deleted_count == 1

