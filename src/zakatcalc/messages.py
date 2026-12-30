"""Ready-to-share summaries in Roman Urdu and English."""
from __future__ import annotations

from .calculator import ZakatResult
from .planner import PaymentPlan


def _fmt(amount) -> str:
    return f"PKR {amount:,.2f}"


def roman_urdu_summary(result: ZakatResult) -> str:
    if result.eligible:
        lines = [
            "Assalam o Alaikum, meri zakat ki calculation ye hai:",
            f"Kul zakatable maal (qarz nikaal kar): {_fmt(result.net_wealth)}",
            f"Nisab ({result.nisab_basis} ki bunyaad par): {_fmt(result.nisab_pkr)}",
            f"Zakat wajib (2.5%): {_fmt(result.zakat_due)}",
        ]
    elif result.shortfall_pkr > 0:
        lines = [
            "Assalam o Alaikum, meri zakat ki calculation ye hai:",
            f"Kul zakatable maal (qarz nikaal kar): {_fmt(result.net_wealth)}",
            f"Nisab ({result.nisab_basis} ki bunyaad par): {_fmt(result.nisab_pkr)}",
            f"Maal nisab se {_fmt(result.shortfall_pkr)} kam hai, "
            "is liye is maal par zakat wajib nahi.",
        ]
    else:
        lines = [
            "Assalam o Alaikum, meri zakat ki calculation ye hai:",
            f"Kul zakatable maal (qarz nikaal kar): {_fmt(result.net_wealth)}",
            f"Nisab ({result.nisab_basis} ki bunyaad par): {_fmt(result.nisab_pkr)}",
            "Maal nisab tak pohanch gaya hai lekin abhi us par ek saal (hawl) "
            "poora nahi hua, is liye zakat abhi wajib nahi.",
        ]
    lines.append(
        "Note: ye sirf calculation hai, fatwa nahi — apne masle ke liye "
        "kisi mustanad aalim se zaroor pooch lein."
    )
    return "\n".join(lines)


def english_summary(result: ZakatResult) -> str:
    lines = [
        f"Net zakatable wealth: {_fmt(result.net_wealth)}",
        f"Nisab ({result.nisab_basis} basis): {_fmt(result.nisab_pkr)}",
        f"Zakat due (2.5%): {_fmt(result.zakat_due)}",
        result.reason,
        result.disclaimer,
    ]
    return "\n".join(lines)


def roman_urdu_plan_summary(plan: PaymentPlan) -> str:
    if plan.remaining == 0:
        return (
            f"Alhamdulillah, kul zakat {_fmt(plan.total_due)} ada ho chuki hai, "
            "kuch baqi nahi."
        )
    per = plan.instalments[0] if plan.instalments else plan.remaining
    return (
        f"Kul zakat {_fmt(plan.total_due)} hai, {_fmt(plan.already_paid)} ada "
        f"ho chuki, {_fmt(plan.remaining)} baqi hai — {len(plan.instalments)} "
        f"qiston mein taqreeban {_fmt(per)} fi qist."
    )
