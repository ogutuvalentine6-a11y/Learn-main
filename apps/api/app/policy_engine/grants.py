from __future__ import annotations

from typing import Dict, FrozenSet, Tuple

from .enums import Action, Resource, Role, Scope

R, L, C, U, D = Action.READ, Action.LIST, Action.CREATE, Action.UPDATE, Action.DELETE
AP, PUB, SH, EX = Action.APPROVE, Action.PUBLISH, Action.SHARE, Action.EXPORT
RES = Resource
NOTE_FULL = (R, L, C, U, D, SH)
CRUD = (R, L, C, U, D)


def _p(resource: Resource, *actions: Action) -> FrozenSet[Tuple[Resource, Action]]:
    return frozenset((resource, a) for a in actions)


def _u(*sets: FrozenSet[Tuple[Resource, Action]]) -> FrozenSet[Tuple[Resource, Action]]:
    out: set = set()
    for s in sets:
        out |= s
    return frozenset(out)


# Default-deny. NOBODY has IMPERSONATE or any write on AUDIT_LOG by role.
# GLOBAL_SUPER_ADMIN has NO base grant on ASSESSMENT, ENROLMENT, CERTIFICATE,
# STUDENT_RECORD or AI_SESSION: those need an approved, expiring runtime Grant.
ROLE_BASE_GRANTS: Dict[Role, FrozenSet[Tuple[Resource, Action]]] = {
    Role.GLOBAL_SUPER_ADMIN: _u(
        _p(RES.USER, R, L, U), _p(RES.INSTITUTION, R, L, U, AP), _p(RES.CAMPUS, R, L),
        _p(RES.DEPARTMENT, R, L), _p(RES.PROGRAMME, R, L), _p(RES.COURSE, R, L),
        _p(RES.LESSON, R, L), _p(RES.LIBRARY_ITEM, R, L), _p(RES.NOTE, *NOTE_FULL),
        _p(RES.TASK, *CRUD), _p(RES.WORKFLOW, R, L, C, AP), _p(RES.AUDIT_LOG, R, L),
        _p(RES.SETTINGS, R, U), _p(RES.REPORT, R, L, EX), _p(RES.INTEGRATION, R, L, U),
        _p(RES.ACCESS_POLICY, R, L), _p(RES.SUPPORT_TICKET, R, L, U),
    ),
    Role.PLATFORM_ADMIN: _u(
        _p(RES.USER, R, L, U), _p(RES.INSTITUTION, R, L), _p(RES.CAMPUS, R, L),
        _p(RES.COURSE, R, L), _p(RES.LIBRARY_ITEM, R, L, C, U, D), _p(RES.NOTE, *NOTE_FULL), _p(RES.TASK, *CRUD),
        _p(RES.AUDIT_LOG, R, L), _p(RES.REPORT, R, L), _p(RES.INTEGRATION, R, L),
        _p(RES.SUPPORT_TICKET, R, L, U), _p(RES.SETTINGS, R),
    ),
    Role.REGIONAL_ADMIN: _u(
        _p(RES.INSTITUTION, R, L), _p(RES.USER, R, L), _p(RES.CAMPUS, R, L),
        _p(RES.COURSE, R, L), _p(RES.NOTE, *NOTE_FULL), _p(RES.TASK, *CRUD),
        _p(RES.REPORT, R, L, EX),
    ),
    Role.COUNTRY_ADMIN: _u(
        _p(RES.INSTITUTION, R, L, AP), _p(RES.USER, R, L), _p(RES.CAMPUS, R, L),
        _p(RES.DEPARTMENT, R, L), _p(RES.PROGRAMME, R, L), _p(RES.COURSE, R, L),
        _p(RES.NOTE, *NOTE_FULL), _p(RES.TASK, *CRUD), _p(RES.REPORT, R, L, EX),
        _p(RES.WORKFLOW, R, L, AP),
    ),
    Role.INSTITUTION_ADMIN: _u(
        _p(RES.USER, R, L, C, U), _p(RES.CAMPUS, R, L, C, U), _p(RES.DEPARTMENT, R, L, C, U),
        _p(RES.PROGRAMME, R, L, C, U), _p(RES.COURSE, R, L, C, U), _p(RES.LESSON, R, L),
        _p(RES.LIBRARY_ITEM, R, L, AP), _p(RES.ENROLMENT, R, L, C), _p(RES.STUDENT_RECORD, R, L),
        _p(RES.ASSESSMENT, R, L), _p(RES.CERTIFICATE, R, L, C), _p(RES.NOTE, *NOTE_FULL),
        _p(RES.TASK, *CRUD), _p(RES.REPORT, R, L, EX), _p(RES.WORKFLOW, R, L, C, AP),
        _p(RES.SUPPORT_TICKET, R, L, C, U),
    ),
    Role.CAMPUS_ADMIN: _u(
        _p(RES.USER, R, L), _p(RES.DEPARTMENT, R, L, C), _p(RES.PROGRAMME, R, L),
        _p(RES.COURSE, R, L, C, U), _p(RES.ENROLMENT, R, L), _p(RES.STUDENT_RECORD, R, L),
        _p(RES.NOTE, *NOTE_FULL), _p(RES.TASK, *CRUD), _p(RES.REPORT, R, L),
    ),
    Role.DEPARTMENT_ADMIN: _u(
        _p(RES.COURSE, R, L, U), _p(RES.PROGRAMME, R, L), _p(RES.USER, R, L),
        _p(RES.NOTE, *NOTE_FULL), _p(RES.TASK, *CRUD), _p(RES.REPORT, R, L),
    ),
    Role.LECTURER: _u(
        _p(RES.COURSE, R, L), _p(RES.LESSON, R, L, C, U), _p(RES.LIBRARY_ITEM, R, L, C),
        _p(RES.ASSESSMENT, R, L, C, U), _p(RES.ENROLMENT, R, L), _p(RES.NOTE, *NOTE_FULL),
        _p(RES.TASK, *CRUD), _p(RES.AI_SESSION, C, R, L), _p(RES.REPORT, R, L),
    ),
    Role.STUDENT: _u(
        _p(RES.COURSE, R, L), _p(RES.LESSON, R, L), _p(RES.LIBRARY_ITEM, R, L),
        _p(RES.ASSESSMENT, R, L), _p(RES.ENROLMENT, R, L), _p(RES.CERTIFICATE, R, L),
        _p(RES.STUDENT_RECORD, R), _p(RES.NOTE, *NOTE_FULL), _p(RES.TASK, *CRUD),
        _p(RES.AI_SESSION, C, R, L, D),
    ),
    Role.PARENT: _u(
        _p(RES.ENROLMENT, R, L), _p(RES.CERTIFICATE, R, L), _p(RES.STUDENT_RECORD, R),
        _p(RES.ASSESSMENT, R), _p(RES.NOTE, *NOTE_FULL),
    ),
    Role.LIBRARIAN: _u(
        _p(RES.LIBRARY_ITEM, R, L, C, U, D, AP, PUB), _p(RES.NOTE, *NOTE_FULL), _p(RES.TASK, *CRUD),
    ),
    Role.MODERATOR: _u(
        _p(RES.LIBRARY_ITEM, R, L, AP), _p(RES.SUPPORT_TICKET, R, L, U),
        _p(RES.USER, R), _p(RES.NOTE, *NOTE_FULL),
    ),
    Role.SUPPORT_AGENT: _u(
        _p(RES.USER, R, L), _p(RES.SUPPORT_TICKET, R, L, C, U), _p(RES.NOTE, *NOTE_FULL),
        _p(RES.TASK, R, L, C, U),
    ),
    Role.AUDITOR: _u(
        _p(RES.AUDIT_LOG, R, L), _p(RES.REPORT, R, L, EX), _p(RES.ACCESS_POLICY, R, L),
    ),
    Role.COMPLIANCE_OFFICER: _u(
        _p(RES.AUDIT_LOG, R, L), _p(RES.ACCESS_POLICY, R, L), _p(RES.REPORT, R, L, EX),
        _p(RES.NOTE, *NOTE_FULL), _p(RES.TASK, *CRUD), _p(RES.WORKFLOW, R, L, AP),
    ),
}

# A role may only be anchored at these scope levels. Anything else is ignored (deny).
ROLE_SCOPE_LEVELS: Dict[Role, FrozenSet[Scope]] = {
    Role.GLOBAL_SUPER_ADMIN: frozenset({Scope.GLOBAL}),
    Role.PLATFORM_ADMIN: frozenset({Scope.GLOBAL}),
    Role.REGIONAL_ADMIN: frozenset({Scope.REGION}),
    Role.COUNTRY_ADMIN: frozenset({Scope.COUNTRY}),
    Role.INSTITUTION_ADMIN: frozenset({Scope.INSTITUTION}),
    Role.CAMPUS_ADMIN: frozenset({Scope.CAMPUS}),
    Role.DEPARTMENT_ADMIN: frozenset({Scope.DEPARTMENT}),
    Role.LECTURER: frozenset({Scope.COURSE}),
    Role.TEACHER: frozenset({Scope.COURSE}),
    Role.STUDENT: frozenset({Scope.SELF}),
    Role.PARENT: frozenset({Scope.SELF}),
    Role.LIBRARIAN: frozenset({Scope.INSTITUTION, Scope.CAMPUS}),
    Role.MODERATOR: frozenset({Scope.GLOBAL, Scope.INSTITUTION, Scope.CAMPUS}),
    Role.SUPPORT_AGENT: frozenset({Scope.GLOBAL, Scope.INSTITUTION}),
    Role.AUDITOR: frozenset({Scope.GLOBAL, Scope.COUNTRY, Scope.INSTITUTION}),
    Role.COMPLIANCE_OFFICER: frozenset({Scope.GLOBAL, Scope.COUNTRY, Scope.INSTITUTION}),
}

# TEACHER shares LECTURER's grants.
ROLE_BASE_GRANTS[Role.TEACHER] = ROLE_BASE_GRANTS[Role.LECTURER]

# Runtime grants can never touch these (audit log is append-only).
NON_DELEGABLE: FrozenSet[Tuple[Resource, Action]] = frozenset(
    (Resource.AUDIT_LOG, a) for a in (Action.CREATE, Action.UPDATE, Action.DELETE)
)


def has_base_grant(role: Role, resource: Resource, action: Action) -> bool:
    return (resource, action) in ROLE_BASE_GRANTS.get(role, frozenset())
