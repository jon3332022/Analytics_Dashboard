"""
User repository implementation.
"""
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.entities import UserEntity, Role
from app.domain.repositories import IUserRepository
from app.db.models import User, UserRole


class UserRepository(IUserRepository):
    """User repository implementation."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    def _to_entity(self, model: User) -> UserEntity:
        """Convert database model to domain entity."""
        return UserEntity(
            id=model.id,
            email=model.email,
            username=model.username,
            full_name=model.full_name,
            role=Role(model.role.value),
            is_active=model.is_active,
            is_verified=model.is_verified,
            created_at=model.created_at,
            last_login=model.last_login,
        )
    
    def _to_model(self, entity: UserEntity) -> User:
        """Convert domain entity to database model."""
        return User(
            id=entity.id if entity.id else None,
            email=entity.email,
            username=entity.username,
            full_name=entity.full_name,
            role=UserRole(entity.role.value),
            is_active=entity.is_active,
            is_verified=entity.is_verified,
            created_at=entity.created_at,
            last_login=entity.last_login,
        )
    
    async def create(self, user: UserEntity) -> UserEntity:
        """Create a new user."""
        db_user = self._to_model(user)
        self.session.add(db_user)
        await self.session.flush()
        await self.session.refresh(db_user)
        return self._to_entity(db_user)
    
    async def get_by_id(self, user_id: int) -> Optional[UserEntity]:
        """Get user by ID."""
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        return self._to_entity(user) if user else None
    
    async def get_by_email(self, email: str) -> Optional[UserEntity]:
        """Get user by email."""
        result = await self.session.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()
        return self._to_entity(user) if user else None
    
    async def get_by_username(self, username: str) -> Optional[UserEntity]:
        """Get user by username."""
        result = await self.session.execute(
            select(User).where(User.username == username)
        )
        user = result.scalar_one_or_none()
        return self._to_entity(user) if user else None
    
    async def update(self, user: UserEntity) -> UserEntity:
        """Update user."""
        result = await self.session.execute(
            select(User).where(User.id == user.id)
        )
        db_user = result.scalar_one()
        
        db_user.email = user.email
        db_user.username = user.username
        db_user.full_name = user.full_name
        db_user.role = UserRole(user.role.value)
        db_user.is_active = user.is_active
        db_user.is_verified = user.is_verified
        db_user.last_login = user.last_login
        
        await self.session.flush()
        await self.session.refresh(db_user)
        return self._to_entity(db_user)
    
    async def delete(self, user_id: int) -> bool:
        """Delete user."""
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        if user:
            await self.session.delete(user)
            await self.session.flush()
            return True
        return False
    
    async def list_all(self, skip: int = 0, limit: int = 100) -> List[UserEntity]:
        """List all users."""
        result = await self.session.execute(
            select(User).offset(skip).limit(limit)
        )
        users = result.scalars().all()
        return [self._to_entity(user) for user in users]
