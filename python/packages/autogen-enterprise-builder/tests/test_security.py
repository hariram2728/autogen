"""Tests for security components."""

import pytest
from autogen_enterprise.security.auth import AuthManager, RBACManager


def test_auth_manager_password_hashing():
    """Test password hashing."""
    auth = AuthManager(secret_key="test-secret")
    
    password = "test-password"
    hashed = auth.get_password_hash(password)
    
    assert hashed != password
    assert auth.verify_password(password, hashed)
    assert not auth.verify_password("wrong-password", hashed)


def test_auth_manager_token_creation():
    """Test JWT token creation."""
    auth = AuthManager(secret_key="test-secret")
    
    token = auth.create_access_token({"sub": "testuser"})
    assert token is not None
    assert isinstance(token, str)
    
    token_data = auth.decode_token(token)
    assert token_data.username == "testuser"


def test_rbac_manager():
    """Test RBAC manager."""
    rbac = RBACManager()
    
    # Add roles
    rbac.add_role("admin", {"read", "write", "delete"})
    rbac.add_role("user", {"read"})
    
    # Assign roles
    rbac.assign_role("alice", "admin")
    rbac.assign_role("bob", "user")
    
    # Check permissions
    assert rbac.has_permission("alice", "delete")
    assert rbac.has_permission("bob", "read")
    assert not rbac.has_permission("bob", "delete")
    
    # Get user permissions
    alice_perms = rbac.get_user_permissions("alice")
    assert "read" in alice_perms
    assert "write" in alice_perms
    assert "delete" in alice_perms
