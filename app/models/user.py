# -*- coding: utf-8 -*-
"""
SQLModel models and DTOs for Users/Items and auth payloads.

We intentionally keep fields/shape compatible with the prior project to avoid
frontend breakage, but the code is reworded and annotated for clarity.
"""

from __future__ import annotations
from typing import Optional, List

from sqlmodel import SQLModel, Field, Relationship

# ---- Shared user properties (base) ----
class UserBase(SQLModel):
    # NOTE: Keep 'email' as str to match original constraints
    email: str = Field(index=True, unique=True)
    is_active: bool = True
    is_superuser: bool = False
    full_name: Optional[str] = None

# ---- Creation payload ----
class UserCreate(UserBase):
    password: str

# ---- Registration payload ----
class UserRegister(SQLModel):
    email: str
    password: str
    full_name: Optional[str] = None

# ---- Update payload for admins ----
class UserUpdate(UserBase):
    email: Optional[str] = None  # override to optional for patching
    password: Optional[str] = None

# ---- Self-update payload ----
class UserUpdateMe(SQLModel):
    full_name: Optional[str] = None
    email: Optional[str] = None

# ---- Password change payload ----
class UpdatePassword(SQLModel):
    current_password: str
    new_password: str

# ---- Database entity ----
class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str
    items: List["Item"] = Relationship(back_populates="owner")

# ---- Response DTOs ----
class UserOut(UserBase):
    id: int

class UsersOut(SQLModel):
    data: List[UserOut]
    count: int

# ---- Item models to mirror previous API ----
class ItemBase(SQLModel):
    title: str
    description: Optional[str] = None

class ItemCreate(ItemBase):
    title: str

class ItemUpdate(ItemBase):
    title: Optional[str] = None

class Item(ItemBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    owner_id: Optional[int] = Field(default=None, foreign_key="user.id", nullable=False)
    owner: Optional["User"] = Relationship(back_populates="items")

class ItemOut(ItemBase):
    id: int
    owner_id: int

class ItemsOut(SQLModel):
    data: List[ItemOut]
    count: int

# ---- Generic messages / tokens (compatible) ----
class Message(SQLModel):
    message: str

class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"

class TokenPayload(SQLModel):
    sub: Optional[int] = None

class NewPassword(SQLModel):
    token: str
    new_password: str
