from sqlalchemy import (
    Column, Integer, String, Numeric, Date, DateTime,
    ForeignKey, CheckConstraint, func
)

from app.core.database import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True
    )

    sex = Column(String(10), nullable=False)
    birth_date = Column(Date, nullable=False)

    height = Column(Numeric(5, 2), nullable=False)
    weight = Column(Numeric(5, 2), nullable=False)

    activity_level = Column(String(20), nullable=False)
    goal = Column(String(20), nullable=False)

    target_weight = Column(Numeric(5, 2), nullable=True)
    weekly_weight_change = Column(Numeric(4, 2), nullable=True)

    custom_calories = Column(Integer, nullable=True)
    custom_protein = Column(Integer, nullable=True)
    custom_fat = Column(Integer, nullable=True)
    custom_carbs = Column(Integer, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "sex IN ('male', 'female')",
            name="ck_user_profiles_sex"
        ),

        CheckConstraint(
            "height > 0",
            name="ck_user_profiles_height"
        ),

        CheckConstraint(
            "weight > 0",
            name="ck_user_profiles_weight"
        ),

        CheckConstraint(
            "activity_level IN ('sedentary', 'light', 'moderate', 'high', 'very_high')",
            name="ck_user_profiles_activity_level"
        ),

        CheckConstraint(
            "goal IN ('weight_loss', 'maintenance', 'weight_gain')",
            name="ck_user_profiles_goal"
        ),

        CheckConstraint(
            "target_weight > 0",
            name="ck_user_profiles_target_weight"
        ),

        CheckConstraint(
            "weekly_weight_change > 0",
            name="ck_user_profiles_weekly_weight_change"
        ),

        CheckConstraint(
            """
            (
                goal = 'maintenance'
                AND target_weight IS NULL
                AND weekly_weight_change IS NULL
            )
            OR
            (
                goal = 'weight_loss'
                AND target_weight IS NOT NULL
                AND target_weight < weight
                AND weekly_weight_change IS NOT NULL
            )
            OR
            (
                goal = 'weight_gain'
                AND target_weight IS NOT NULL
                AND target_weight > weight
                AND weekly_weight_change IS NOT NULL
            )
            """,
            name="ck_user_profiles_goal_parameters"
        ),

        CheckConstraint(
            "custom_calories > 0",
            name="ck_user_profiles_custom_calories"
        ),

        CheckConstraint(
            "custom_protein >= 0",
            name="ck_user_profiles_custom_protein"
        ),

        CheckConstraint(
            "custom_fat >= 0",
            name="ck_user_profiles_custom_fat"
        ),

        CheckConstraint(
            "custom_carbs >= 0",
            name="ck_user_profiles_custom_carbs"
        ),
    )