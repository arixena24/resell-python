from __future__ import annotations
from pydantic import BaseModel, Field

class UserOut(BaseModel):
    id: int
    email: str
    name: str

class LoginIn(BaseModel):
    # Hackathon-friendly: accept email/name and mint a JWT.
    # Swap this for Google OAuth/Cognito later.
    email: str
    name: str = ""

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ListingCreate(BaseModel):
    title: str = Field(..., max_length=140)
    description: str = ""
    price_cents: int = Field(..., ge=0)
    category: str = Field(..., max_length=60)
    condition: str = Field("good", max_length=30)
    image_url: str | None = None

class ListingOut(BaseModel):
    id: int
    seller_id: int
    title: str
    description: str
    price_cents: int
    category: str
    condition: str
    is_active: bool
    image_url: str | None = None

class FavoriteOut(BaseModel):
    favorited: bool

class PresignIn(BaseModel):
    filename: str

class PresignOut(BaseModel):
    upload_url: str
    public_url: str

class ChatCreate(BaseModel):
    listing_id: int
    seller_id: int

class ChatOut(BaseModel):
    id: int
    buyer_id: int
    seller_id: int
    listing_id: int

class MessageCreate(BaseModel):
    chat_id: int
    body: str

class MessageOut(BaseModel):
    id: int
    chat_id: int
    sender_id: int
    body: str
