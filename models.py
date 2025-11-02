from pydantic import BaseModel, Field, GetJsonSchemaHandler
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import core_schema
from typing import Optional, List, Any
from bson import ObjectId

# --- Custom ObjectId for Pydantic v2 ---
# This updated class correctly defines the validation and serialization
# schema for Pydantic, resolving the SchemaError.
class PyObjectId(ObjectId):
    @classmethod
    def __get_pydantic_core_schema__(
        cls,
        _source_type: Any,
        _handler: Any,
    ) -> core_schema.CoreSchema:
        """
        Return a pydantic-core schema that validates strings and ObjectIds.
        """
        return core_schema.json_or_python_schema(
            json_schema=core_schema.str_schema(),
            python_schema=core_schema.union_schema(
                [
                    core_schema.is_instance_schema(ObjectId),
                    core_schema.chain_schema(
                        [
                            core_schema.str_schema(),
                            core_schema.no_info_plain_validator_function(cls._validate),
                        ]
                    ),
                ]
            ),
            serialization=core_schema.plain_serializer_function_ser_schema(
                lambda x: str(x)
            ),
        )

    @classmethod
    def _validate(cls, v: str) -> ObjectId:
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)
    
    @classmethod
    def __get_pydantic_json_schema__(
        cls, _core_schema: core_schema.CoreSchema, handler: GetJsonSchemaHandler
    ) -> JsonSchemaValue:
        # For OpenAPI schema, represent it as a string with a specific format
        return handler(core_schema.str_schema(format="bson-objectid"))


# --- Token Models ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# --- User Models ---
class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: PyObjectId = Field(alias="_id", default=None)
    
    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        populate_by_name = True


class UserInDB(User):
    hashed_password: str

# --- Product Models ---
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    id: PyObjectId = Field(alias="_id", default=None)
    owner_username: str
    
    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        populate_by_name = True


# --- Barter Models ---
class BarterRequestBase(BaseModel):
    product_id_offered: str
    product_id_requested: str
    status: str = "pending" # pending, accepted, rejected

class BarterRequestCreate(BarterRequestBase):
    pass

class BarterRequest(BarterRequestBase):
    id: PyObjectId = Field(alias="_id", default=None)
    requester_username: str
    responder_username: str
    
    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        populate_by_name = True


# --- Purchase Models ---
class PurchaseCreate(BaseModel):
    product_id: str
    delivery_address: str


class Purchase(BaseModel):
    id: PyObjectId = Field(alias="_id", default=None)
    product_id: str
    product_name: str
    price: float
    buyer_username: str
    seller_username: str
    delivery_address: str
    status: str = "new"  # new, shipped, delivered, cancelled
    created_at: str

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        populate_by_name = True


# --- Notification Models ---
class Notification(BaseModel):
    id: PyObjectId = Field(alias="_id", default=None)
    # Prefer generic recipient to support various notification types
    recipient_username: str
    buyer_username: str | None = None
    seller_username: str | None = None
    product_name: str
    product_id: str
    created_at: str
    read: bool = False
    type: str = "purchase"  # purchase | barter_accepted

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        populate_by_name = True

