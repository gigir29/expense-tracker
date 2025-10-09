"""
Common schemas for API responses
"""

from typing import Optional, Any, Dict
from pydantic import BaseModel


# ============================================
# ERROR RESPONSE SCHEMAS
# ============================================


class ErrorResponse(BaseModel):
    """
    Standard error response schema
    """

    detail: str
    error_code: Optional[str] = None
    field: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "detail": "Resource not found",
                },
                {
                    "detail": "Validation error",
                    "error_code": "VALIDATION_ERROR",
                    "field": "email",
                },
            ]
        }
    }


class ValidationErrorResponse(BaseModel):
    """
    Validation error response (422)
    """

    detail: list[Dict[str, Any]]

    model_config = {
        "json_schema_extra": {
            "example": {
                "detail": [
                    {
                        "type": "string_too_short",
                        "loc": ["body", "name"],
                        "msg": "String should have at least 1 character",
                        "input": "",
                    }
                ]
            }
        }
    }


# ============================================
# SUCCESS RESPONSE SCHEMAS
# ============================================


class MessageResponse(BaseModel):
    """
    Simple message response
    """

    message: str
    success: bool = True

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "message": "Operation completed successfully",
                    "success": True,
                },
                {
                    "message": "Category deleted successfully",
                    "success": True,
                },
            ]
        }
    }


# ============================================
# COMMON ERROR RESPONSES
# ============================================

# Standard error responses that can be referenced in endpoints
COMMON_RESPONSES = {
    400: {
        "description": "Bad Request",
        "content": {
            "application/json": {
                "examples": {
                    "duplicate": {
                        "summary": "Duplicate resource",
                        "value": {
                            "detail": "Category with this name already exists"
                        },
                    },
                    "invalid_operation": {
                        "summary": "Invalid operation",
                        "value": {
                            "detail": "Cannot delete category with expenses"
                        },
                    },
                }
            }
        },
    },
    401: {
        "description": "Unauthorized",
        "content": {
            "application/json": {
                "example": {"detail": "Not authenticated"}
            }
        },
    },
    403: {
        "description": "Forbidden",
        "content": {
            "application/json": {
                "example": {"detail": "Not enough permissions"}
            }
        },
    },
    404: {
        "description": "Not Found",
        "content": {
            "application/json": {
                "example": {"detail": "Resource not found"}
            }
        },
    },
    422: {
        "description": "Validation Error",
        "model": ValidationErrorResponse,
    },
    500: {
        "description": "Internal Server Error",
        "content": {
            "application/json": {
                "example": {
                    "detail": "Internal server error",
                    "message": "An unexpected error occurred",
                }
            }
        },
    },
}

