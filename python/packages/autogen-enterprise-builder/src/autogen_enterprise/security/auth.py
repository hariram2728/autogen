"""Authentication and authorization utilities."""

from datetime import datetime, timedelta
from typing import Any, Dict, Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel


class TokenData(BaseModel):
    """Token data model."""
    
    username: Optional[str] = None
    scopes: list[str] = []


class AuthManager:
    """Manages authentication and authorization."""
    
    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 30,
    ):
        """Initialize auth manager.
        
        Args:
            secret_key: Secret key for JWT encoding
            algorithm: JWT algorithm
            access_token_expire_minutes: Token expiration time
        """
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire_minutes = access_token_expire_minutes
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash.
        
        Args:
            plain_password: Plain text password
            hashed_password: Hashed password
            
        Returns:
            True if password matches
        """
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Hash password.
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password
        """
        return self.pwd_context.hash(password)
    
    def create_access_token(
        self,
        data: Dict[str, Any],
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        """Create JWT access token.
        
        Args:
            data: Token payload data
            expires_delta: Token expiration time
            
        Returns:
            Encoded JWT token
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        
        return encoded_jwt
    
    def decode_token(self, token: str) -> TokenData:
        """Decode and verify JWT token.
        
        Args:
            token: JWT token
            
        Returns:
            Token data
            
        Raises:
            JWTError: If token is invalid
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            username: str = payload.get("sub")
            scopes: list[str] = payload.get("scopes", [])
            
            if username is None:
                raise JWTError("Invalid token")
            
            return TokenData(username=username, scopes=scopes)
        except JWTError as e:
            raise JWTError(f"Could not validate credentials: {e}")


class RBACManager:
    """Role-Based Access Control manager."""
    
    def __init__(self) -> None:
        """Initialize RBAC manager."""
        self.roles: Dict[str, set[str]] = {}
        self.user_roles: Dict[str, set[str]] = {}
    
    def add_role(self, role: str, permissions: set[str]) -> None:
        """Add role with permissions.
        
        Args:
            role: Role name
            permissions: Set of permissions
        """
        self.roles[role] = permissions
    
    def assign_role(self, user: str, role: str) -> None:
        """Assign role to user.
        
        Args:
            user: Username
            role: Role name
        """
        if user not in self.user_roles:
            self.user_roles[user] = set()
        self.user_roles[user].add(role)
    
    def has_permission(self, user: str, permission: str) -> bool:
        """Check if user has permission.
        
        Args:
            user: Username
            permission: Permission to check
            
        Returns:
            True if user has permission
        """
        user_roles = self.user_roles.get(user, set())
        
        for role in user_roles:
            if permission in self.roles.get(role, set()):
                return True
        
        return False
    
    def get_user_permissions(self, user: str) -> set[str]:
        """Get all permissions for user.
        
        Args:
            user: Username
            
        Returns:
            Set of permissions
        """
        permissions = set()
        user_roles = self.user_roles.get(user, set())
        
        for role in user_roles:
            permissions.update(self.roles.get(role, set()))
        
        return permissions
