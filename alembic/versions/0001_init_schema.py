"""init schema

Revision ID: 0001_init_schema
Revises: 
Create Date: 2025-12-25
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_init_schema'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        'documents',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('title', sa.String()),
        sa.Column('source_type', sa.String()),
        sa.Column('uri', sa.String()),
        sa.Column('language', sa.String()),
        sa.Column('author', sa.String()),
        sa.Column('cohort', sa.String()),
        sa.Column('topic', sa.String()),
        sa.Column('hash', sa.String()),
        sa.Column('created_at', sa.DateTime()),
    )

    op.create_table(
        'document_chunks',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('document_id', sa.String(), sa.ForeignKey('documents.id', ondelete='CASCADE')),
        sa.Column('chunk_index', sa.Integer()),
        sa.Column('text', sa.Text()),
        sa.Column('page_start', sa.Integer()),
        sa.Column('page_end', sa.Integer()),
        sa.Column('line_start', sa.Integer()),
        sa.Column('line_end', sa.Integer()),
        sa.Column('headings_path', sa.Text()),
        sa.Column('section_title', sa.String()),
        sa.Column('tokens', sa.Integer()),
    )

    op.create_table(
        'sources',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('document_id', sa.String(), sa.ForeignKey('documents.id'), nullable=True),
        sa.Column('url', sa.String()),
        sa.Column('domain', sa.String()),
        sa.Column('credibility_score', sa.Float()),
        sa.Column('last_fetched_at', sa.DateTime()),
    )

    op.create_table(
        'citations',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('piece_id', sa.String()),
        sa.Column('section_id', sa.String()),
        sa.Column('paragraph_index', sa.Integer()),
        sa.Column('chunk_id', sa.String(), sa.ForeignKey('document_chunks.id'), nullable=True),
        sa.Column('source_url', sa.String()),
        sa.Column('title', sa.Text()),
        sa.Column('snippet', sa.Text()),
        sa.Column('page', sa.Integer()),
        sa.Column('line_start', sa.Integer()),
        sa.Column('line_end', sa.Integer()),
        sa.Column('confidence', sa.Float()),
        sa.Column('created_at', sa.DateTime()),
    )


def downgrade() -> None:
    op.drop_table('citations')
    op.drop_table('sources')
    op.drop_table('document_chunks')
    op.drop_table('documents')
