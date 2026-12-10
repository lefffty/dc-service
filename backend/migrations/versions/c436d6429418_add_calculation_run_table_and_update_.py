"""add calculation_run table and update calculation_result relations

Revision ID: c436d6429418
Revises: ee32bcbad43d
Create Date: 2026-12-10 12:52:06.068247

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'c436d6429418'
down_revision: Union[str, Sequence[str], None] = 'ee32bcbad43d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # 1. Создаем таблицу calculation_run
    op.create_table('calculation_run',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='Идентификатор прогона'),
        sa.Column('project_id', sa.Integer(), nullable=False, comment='Ссылка на проект'),
        sa.Column('user_id', sa.Integer(), nullable=False, comment='Ссылка на пользователя'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False, comment='Время создания прогона'),
        sa.Column('status', sa.Enum('pending', 'complete', 'failed', name='calculationrunstatus'), server_default='pending', nullable=False, comment='Статус прогона'),
        sa.ForeignKeyConstraint(['project_id'], ['project.id'], name='fk_calculation_run_project_id'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], name='fk_calculation_run_user_id'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # ВНИМАНИЕ: Удалены лишние alter_column для alternative (latitude/longitude), 
    # так как это шум автогенерации. Если они вам нужны, оставьте.
    
    # 2. Обновляем calculation_result
    # Если таблица не пуста, лучше сначала добавить nullable=True, заполнить данные, а потом сделать nullable=False.
    # Здесь предполагается, что таблица пуста (например, в dev-среде).
    op.add_column('calculation_result', sa.Column('run_id', sa.Integer(), nullable=False, comment='Ссылка на прогон'))
    
    op.drop_constraint(op.f('calculation_result_project_id_fkey'), 'calculation_result', type_='foreignkey')
    
    # Явно задаем имя для нового констрейнта!
    op.create_foreign_key(
        'fk_calculation_result_run_id', 
        'calculation_result', 
        'calculation_run', 
        ['run_id'], 
        ['id']
    )
    
    op.drop_column('calculation_result', 'project_id')
    op.drop_column('calculation_result', 'calculated_at')
    
    # 3. Обновляем project
    op.alter_column('project', 'created_at',
               existing_type=postgresql.TIMESTAMP(),
               nullable=False)


def downgrade() -> None:
    """Downgrade schema."""
    # 1. Откатываем project
    op.alter_column('project', 'created_at',
               existing_type=postgresql.TIMESTAMP(),
               nullable=True)
               
    # 2. Откатываем calculation_result
    # Сначала добавляем старые колонки как nullable, чтобы не было ошибки, если есть данные
    op.add_column('calculation_result', sa.Column('calculated_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True, comment='Дата и время получения результата'))
    op.add_column('calculation_result', sa.Column('project_id', sa.INTEGER(), autoincrement=False, nullable=True, comment='Ссылка на проект'))
    
    # Удаляем новый констрейнт (используем явное имя!)
    op.drop_constraint('fk_calculation_result_run_id', 'calculation_result', type_='foreignkey')
    
    # Восстанавливаем старый констрейнт
    op.create_foreign_key(op.f('calculation_result_project_id_fkey'), 'calculation_result', 'project', ['project_id'], ['id'])
    
    # Удаляем run_id
    op.drop_column('calculation_result', 'run_id')
    
    # 3. Удаляем таблицу calculation_run
    op.drop_table('calculation_run')
