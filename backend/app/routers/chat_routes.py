from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, desc

from ..db import get_db
from ..models import Chat, Message, Listing, User
from ..schemas import ChatCreate, ChatOut, MessageCreate, MessageOut
from ..auth import get_current_user

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/chats", response_model=ChatOut)
def create_chat(payload: ChatCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    listing = db.get(Listing, payload.listing_id)
    if not listing:
        raise HTTPException(404, "Listing not found")
    # buyer is current user; seller is provided (or inferred from listing)
    seller_id = payload.seller_id or listing.seller_id

    existing = db.execute(
        select(Chat).where(Chat.buyer_id == user.id, Chat.seller_id == seller_id, Chat.listing_id == payload.listing_id)
    ).scalar_one_or_none()
    if existing:
        return ChatOut(id=existing.id, buyer_id=existing.buyer_id, seller_id=existing.seller_id, listing_id=existing.listing_id)

    chat = Chat(buyer_id=user.id, seller_id=seller_id, listing_id=payload.listing_id)
    db.add(chat)
    db.commit()
    db.refresh(chat)
    return ChatOut(id=chat.id, buyer_id=chat.buyer_id, seller_id=chat.seller_id, listing_id=chat.listing_id)

@router.get("/chats", response_model=list[ChatOut])
def list_chats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.execute(select(Chat).where((Chat.buyer_id == user.id) | (Chat.seller_id == user.id)).order_by(desc(Chat.id))).scalars().all()
    return [ChatOut(id=c.id, buyer_id=c.buyer_id, seller_id=c.seller_id, listing_id=c.listing_id) for c in rows]

@router.post("/messages", response_model=MessageOut)
def send_message(payload: MessageCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    chat = db.get(Chat, payload.chat_id)
    if not chat:
        raise HTTPException(404, "Chat not found")
    if user.id not in (chat.buyer_id, chat.seller_id):
        raise HTTPException(403, "Not a participant")

    msg = Message(chat_id=chat.id, sender_id=user.id, body=payload.body.strip())
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return MessageOut(id=msg.id, chat_id=msg.chat_id, sender_id=msg.sender_id, body=msg.body)

@router.get("/chats/{chat_id}/messages", response_model=list[MessageOut])
def get_messages(chat_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    chat = db.get(Chat, chat_id)
    if not chat:
        raise HTTPException(404, "Chat not found")
    if user.id not in (chat.buyer_id, chat.seller_id):
        raise HTTPException(403, "Not a participant")
    rows = db.execute(select(Message).where(Message.chat_id == chat_id).order_by(Message.id)).scalars().all()
    return [MessageOut(id=m.id, chat_id=m.chat_id, sender_id=m.sender_id, body=m.body) for m in rows]
