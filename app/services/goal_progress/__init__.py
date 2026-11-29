from typing import Dict
from app.domain.enums import GoalType
from app.services.goal_progress.base import ProgressStrategy
from app.services.goal_progress.savings_target import SavingsTargetStrategy
from app.services.goal_progress.spending_cap import SpendingCapStrategy
from app.services.goal_progress.income_target import IncomeTargetStrategy
from app.services.goal_progress.sinking_fund import SinkingFundStrategy

STRATEGIES: Dict[str, ProgressStrategy] = {
    GoalType.SAVINGS_TARGET.value: SavingsTargetStrategy(),
    GoalType.SPENDING_CAP.value: SpendingCapStrategy(),
    GoalType.INCOME_TARGET.value: IncomeTargetStrategy(),
    GoalType.SINKING_FUND.value: SinkingFundStrategy(),
}


def get_progress_strategy(goal_type: str) -> ProgressStrategy:
    strategy = STRATEGIES.get(goal_type)
    if not strategy:
        raise ValueError(f"No progress strategy registered for goal type '{goal_type}'")
    return strategy
