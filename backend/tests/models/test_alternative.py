from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import Alternative

from tests.factories import (
    AlternativeFactory,
    CalculationResultFactory,
)


async def test_relationship_between_alternative_and_calculation_results(db_session):
    alternative = AlternativeFactory(name="Test project")
    calc_res = CalculationResultFactory(alternative=alternative)
    db_session.add_all([alternative, calc_res])
    await db_session.flush()
    calc_res_id = calc_res.id
    alt_id = alternative.id
    await db_session.commit()

    stmt = (
        select(Alternative)
        .where(Alternative.id == alt_id)
        .options(selectinload(Alternative.calculation_results))
    )
    result = await db_session.execute(stmt)

    calc_results = list(result.scalar_one().calculation_results)

    assert len(calc_results) == 1
    assert [calc_res.id for calc_res in calc_results] == [calc_res_id]
