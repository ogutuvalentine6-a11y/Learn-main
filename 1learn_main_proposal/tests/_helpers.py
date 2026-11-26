import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from policy_engine import (  # noqa: E402
    MFA, Action, DecisionCode, Grant, NoteVisibility, POLICY_VERSION, Principal, Purpose,
    Resource, Role, Scope, ScopeNode, Sensitivity, TargetContext, anchor_matches,
    can, chain_is_well_formed, evaluate, query_scope,
)
from policy_engine.grants import (  # noqa: E402
    NON_DELEGABLE, ROLE_BASE_GRANTS, ROLE_SCOPE_LEVELS, has_base_grant,
)

NOW = datetime(2026, 11, 19, 12, 0, tzinfo=timezone.utc)

GLOBAL_N = ScopeNode(Scope.GLOBAL, "platform")
KE, UG = ScopeNode(Scope.COUNTRY, "ke"), ScopeNode(Scope.COUNTRY, "ug")
I1, I2, I3 = (ScopeNode(Scope.INSTITUTION, x) for x in ("inst-1", "inst-2", "inst-3"))
C1, C2 = ScopeNode(Scope.CAMPUS, "camp-1"), ScopeNode(Scope.CAMPUS, "camp-2")
D1, D2 = ScopeNode(Scope.DEPARTMENT, "dept-1"), ScopeNode(Scope.DEPARTMENT, "dept-2")
CO1, CO2 = ScopeNode(Scope.COURSE, "course-1"), ScopeNode(Scope.COURSE, "course-2")

CH_I1 = (GLOBAL_N, KE, I1)
CH_I2 = (GLOBAL_N, KE, I2)
CH_I3 = (GLOBAL_N, UG, I3)
CH_C1 = CH_I1 + (C1,)
CH_C2 = CH_I1 + (C2,)
CH_D1 = CH_C1 + (D1,)
CH_D2 = CH_C1 + (D2,)
CH_CO1 = CH_D1 + (CO1,)
CH_CO2 = CH_D1 + (CO2,)


def P(role, anchors, uid="u-1", **kw):
    base = dict(account_active=True, account_verified=True, session_age_seconds=0)
    base.update(kw)
    return Principal(uid, role, tuple(anchors), **base)


def T(resource, chain, **kw):
    return TargetContext(resource, tuple(chain), chain_verified=True, **kw)


def GR(resource, action, anchor, approver="u-sec", purpose=None, hours=1, revoked=False, gid="g-1"):
    return Grant(gid, resource, action, anchor, approver, NOW + timedelta(hours=hours),
                 purpose, revoked)


def ev(principal, resource, action, target=None, now=NOW):
    return evaluate(principal, resource, action, target, now=now)
