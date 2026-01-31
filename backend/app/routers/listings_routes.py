from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, desc, or_

from ..db import get_db
from ..models import Listing, Favorite
from ..schemas import ListingCreate, ListingOut, FavoriteOut
from ..auth import get_current_user
from ..models import User

router = APIRouter(prefix="/listings", tags=["listings"])

@router.post("", response_model=ListingOut)
def create_listing(payload: ListingCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    listing = Listing(
        seller_id=user.id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        price_cents=payload.price_cents,
        category=payload.category.strip(),
        condition=payload.condition.strip(),
        image_url=payload.image_url,
    )
    db.add(listing)
    db.commit()
    db.refresh(listing)
    return ListingOut(**listing.__dict__)

@router.get("", response_model=list[ListingOut])
def feed(
    limit: int = Query(30, ge=1, le=100),
    cursor: int | None = None,
    category: str | None = None,
    q: str | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(Listing).where(Listing.is_active == True)
    if cursor is not None:
        stmt = stmt.where(Listing.id < cursor)
    if category:
        stmt = stmt.where(Listing.category == category)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(or_(Listing.title.ilike(like), Listing.description.ilike(like)))
    stmt = stmt.order_by(desc(Listing.id)).limit(limit)
    rows = db.execute(stmt).scalars().all()
    return [ListingOut(**r.__dict__) for r in rows]

@router.get("/{listing_id}", response_model=ListingOut)
def get_listing(listing_id: int, db: Session = Depends(get_db)):
    listing = db.get(Listing, listing_id)
    if not listing:
        raise HTTPException(404, "Listing not found")
    return ListingOut(**listing.__dict__)

@router.post("/{listing_id}/favorite", response_model=FavoriteOut)
def toggle_favorite(listing_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    listing = db.get(Listing, listing_id)
    if not listing:
        raise HTTPException(404, "Listing not found")

    fav = db.get(Favorite, {"user_id": user.id, "listing_id": listing_id})
    if fav:
        db.delete(fav)
        db.commit()
        return FavoriteOut(favorited=False)

    db.add(Favorite(user_id=user.id, listing_id=listing_id))
    db.commit()
    return FavoriteOut(favorited=True)
