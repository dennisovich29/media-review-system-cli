"""Input validation helper functions for CLI scripts."""

from registry.service_registry import ServiceRegistry
from models.user import User


def prompt_and_validate_user(prompt_message: str = "Enter username: ") -> User | None:
    """
    Prompt for username and validate user exists.
    
    Args:
        prompt_message: Custom prompt message for username input
        
    Returns:
        User object if found, None if validation fails
    """
    user_service = ServiceRegistry.get_user_service()
    
    user_name = input(prompt_message).strip()
    
    if not user_name:
        print("✘ Username cannot be empty.")
        return None
    
    user = user_service.get_user_by_name(user_name)
    if not user:
        print(f"✘ User '{user_name}' not found. Create user first.")
        return None
    
    print(f"✔ User found: ID={user.id}, Name={user.name}")
    return user


def prompt_for_input(prompt_message: str, allow_empty: bool = False) -> str | None:
    """
    Prompt for generic input with optional empty validation.
    
    Args:
        prompt_message: Prompt message to display
        allow_empty: Whether to allow empty input
        
    Returns:
        Input string or None if empty and not allowed
    """
    value = input(prompt_message).strip()
    
    if not value and not allow_empty:
        print("✘ Input cannot be empty.")
        return None
    
    return value
