import sqlalchemy as sa
from alembic import op

revision = "0002_investigations"
down_revision = "0001_events"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "investigation_runs",
        sa.Column("run_id", sa.String(36), primary_key=True),
        sa.Column("report", sa.JSON(), nullable=False),
    )
    op.execute("CREATE ROLE sentinel_investigator NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE")
    op.execute("GRANT USAGE ON SCHEMA public TO sentinel_investigator")
    op.execute("GRANT SELECT ON security_events TO sentinel_investigator")
    op.execute("GRANT sentinel_investigator TO CURRENT_USER")


def downgrade() -> None:
    op.execute("REVOKE sentinel_investigator FROM CURRENT_USER")
    op.execute("REVOKE SELECT ON security_events FROM sentinel_investigator")
    op.execute("REVOKE USAGE ON SCHEMA public FROM sentinel_investigator")
    op.execute("DROP ROLE sentinel_investigator")
    op.drop_table("investigation_runs")
