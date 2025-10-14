"""Add database indexes for performance optimization

Revision ID: 20241014_0001_add_indexes
Revises: 20251008_0000-initial_migration
Create Date: 2024-10-14 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '20241014_0001_add_indexes'
down_revision = '20251008_0000-initial_migration'
branch_labels = None
depends_on = None


def upgrade():
    """Add performance indexes"""
    
    # Users table indexes
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    op.create_index('ix_users_created_at', 'users', ['created_at'])
    op.create_index('ix_users_is_active', 'users', ['is_active'])
    
    # Categories table indexes
    op.create_index('ix_categories_name', 'categories', ['name'])
    op.create_index('ix_categories_user_id', 'categories', ['user_id'])
    op.create_index('ix_categories_is_default', 'categories', ['is_default'])
    op.create_index('ix_categories_user_default', 'categories', ['user_id', 'is_default'])
    
    # Expenses table indexes - Critical for performance
    op.create_index('ix_expenses_user_id', 'expenses', ['user_id'])
    op.create_index('ix_expenses_date', 'expenses', ['date'])
    op.create_index('ix_expenses_category_id', 'expenses', ['category_id'])
    op.create_index('ix_expenses_payment_method', 'expenses', ['payment_method'])
    op.create_index('ix_expenses_amount', 'expenses', ['amount'])
    op.create_index('ix_expenses_deleted_at', 'expenses', ['deleted_at'])
    
    # Composite indexes for common query patterns
    op.create_index('ix_expenses_user_date', 'expenses', ['user_id', 'date'])
    op.create_index('ix_expenses_user_category', 'expenses', ['user_id', 'category_id'])
    op.create_index('ix_expenses_user_payment', 'expenses', ['user_id', 'payment_method'])
    op.create_index('ix_expenses_user_deleted', 'expenses', ['user_id', 'deleted_at'])
    
    # Partial index for active expenses (most common query)
    op.create_index(
        'ix_expenses_user_active', 
        'expenses', 
        ['user_id', 'date'], 
        postgresql_where=sa.text('deleted_at IS NULL')
    )
    
    # Index for date range queries
    op.create_index('ix_expenses_date_range', 'expenses', ['date', 'user_id'])
    
    # Index for amount-based queries
    op.create_index('ix_expenses_amount_user', 'expenses', ['amount', 'user_id'])
    
    # Email verification tokens indexes
    op.create_index('ix_email_verification_tokens_user_id', 'email_verification_tokens', ['user_id'])
    op.create_index('ix_email_verification_tokens_token', 'email_verification_tokens', ['token'], unique=True)
    op.create_index('ix_email_verification_tokens_expires_at', 'email_verification_tokens', ['expires_at'])
    
    # Password reset tokens indexes
    op.create_index('ix_password_reset_tokens_user_id', 'password_reset_tokens', ['user_id'])
    op.create_index('ix_password_reset_tokens_token', 'password_reset_tokens', ['token'], unique=True)
    op.create_index('ix_password_reset_tokens_expires_at', 'password_reset_tokens', ['expires_at'])


def downgrade():
    """Remove performance indexes"""
    
    # Remove indexes in reverse order
    op.drop_index('ix_password_reset_tokens_expires_at', 'password_reset_tokens')
    op.drop_index('ix_password_reset_tokens_token', 'password_reset_tokens')
    op.drop_index('ix_password_reset_tokens_user_id', 'password_reset_tokens')
    
    op.drop_index('ix_email_verification_tokens_expires_at', 'email_verification_tokens')
    op.drop_index('ix_email_verification_tokens_token', 'email_verification_tokens')
    op.drop_index('ix_email_verification_tokens_user_id', 'email_verification_tokens')
    
    op.drop_index('ix_expenses_amount_user', 'expenses')
    op.drop_index('ix_expenses_date_range', 'expenses')
    op.drop_index('ix_expenses_user_active', 'expenses')
    op.drop_index('ix_expenses_user_deleted', 'expenses')
    op.drop_index('ix_expenses_user_payment', 'expenses')
    op.drop_index('ix_expenses_user_category', 'expenses')
    op.drop_index('ix_expenses_user_date', 'expenses')
    
    op.drop_index('ix_expenses_deleted_at', 'expenses')
    op.drop_index('ix_expenses_amount', 'expenses')
    op.drop_index('ix_expenses_payment_method', 'expenses')
    op.drop_index('ix_expenses_category_id', 'expenses')
    op.drop_index('ix_expenses_date', 'expenses')
    op.drop_index('ix_expenses_user_id', 'expenses')
    
    op.drop_index('ix_categories_user_default', 'categories')
    op.drop_index('ix_categories_is_default', 'categories')
    op.drop_index('ix_categories_user_id', 'categories')
    op.drop_index('ix_categories_name', 'categories')
    
    op.drop_index('ix_users_is_active', 'users')
    op.drop_index('ix_users_created_at', 'users')
    op.drop_index('ix_users_email', 'users')
