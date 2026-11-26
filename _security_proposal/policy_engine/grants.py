from __future__ import annotations
from .enums import Action, Resource, Role

ROLE_BASE_GRANTS = {
    Role.GLOBAL_SUPER_ADMIN: frozenset({
        (Resource.USER, Action.READ), (Resource.USER, Action.UPDATE),
        (Resource.INSTITUTION, Action.READ), (Resource.INSTITUTION, Action.UPDATE),
        (Resource.INSTITUTION, Action.APPROVE),
        (Resource.CAMPUS, Action.READ), (Resource.DEPARTMENT, Action.READ),
        (Resource.PROGRAMME, Action.READ),
        (Resource.COURSE, Action.READ), (Resource.LESSON, Action.READ),
        (Resource.NOTE, Action.READ), (Resource.NOTE, Action.CREATE),
        (Resource.TASK, Action.READ), (Resource.TASK, Action.CREATE),
        (Resource.AUDIT_LOG, Action.READ),
        (Resource.SETTINGS, Action.READ), (Resource.SETTINGS, Action.UPDATE),
        (Resource.REPORT, Action.READ), (Resource.REPORT, Action.EXPORT),
        (Resource.INTEGRATION, Action.READ), (Resource.INTEGRATION, Action.UPDATE),
    }),
    Role.PLATFORM_ADMIN: frozenset({
        (Resource.USER, Action.READ), (Resource.USER, Action.UPDATE),
        (Resource.INSTITUTION, Action.READ),
        (Resource.NOTE, Action.READ), (Resource.NOTE, Action.CREATE),
        (Resource.AUDIT_LOG, Action.READ), (Resource.REPORT, Action.READ),
    }),
    Role.INSTITUTION_ADMIN: frozenset({
        (Resource.USER, Action.READ), (Resource.USER, Action.CREATE), (Resource.USER, Action.UPDATE),
        (Resource.CAMPUS, Action.READ), (Resource.CAMPUS, Action.CREATE), (Resource.CAMPUS, Action.UPDATE),
        (Resource.DEPARTMENT, Action.READ), (Resource.DEPARTMENT, Action.CREATE),
        (Resource.PROGRAMME, Action.READ), (Resource.PROGRAMME, Action.CREATE),
        (Resource.COURSE, Action.READ), (Resource.COURSE, Action.CREATE),
        (Resource.NOTE, Action.READ), (Resource.NOTE, Action.CREATE),
        (Resource.TASK, Action.READ), (Resource.TASK, Action.CREATE),
        (Resource.REPORT, Action.READ), (Resource.REPORT, Action.EXPORT),
    }),
    Role.CAMPUS_ADMIN: frozenset({
        (Resource.USER, Action.READ), (Resource.DEPARTMENT, Action.READ),
        (Resource.PROGRAMME, Action.READ),
        (Resource.COURSE, Action.READ), (Resource.COURSE, Action.CREATE),
        (Resource.NOTE, Action.READ), (Resource.NOTE, Action.CREATE),
    }),
    Role.DEPARTMENT_ADMIN: frozenset({
        (Resource.COURSE, Action.READ), (Resource.COURSE, Action.UPDATE),
        (Resource.USER, Action.READ),
        (Resource.NOTE, Action.READ), (Resource.NOTE, Action.CREATE),
    }),
    Role.LECTURER: frozenset({
        (Resource.COURSE, Action.READ),
        (Resource.LESSON, Action.READ), (Resource.LESSON, Action.CREATE), (Resource.LESSON, Action.UPDATE),
        (Resource.RESOURCE, Action.READ), (Resource.RESOURCE, Action.CREATE),
        (Resource.ASSESSMENT, Action.READ), (Resource.ASSESSMENT, Action.CREATE),
        (Resource.ENROLMENT, Action.READ),
        (Resource.NOTE, Action.READ), (Resource.NOTE, Action.CREATE),
        (Resource.AI_SESSION, Action.CREATE), (Resource.AI_SESSION, Action.READ),
    }),
    Role.STUDENT: frozenset({
        (Resource.COURSE, Action.READ), (Resource.LESSON, Action.READ),
        (Resource.RESOURCE, Action.READ), (Resource.ASSESSMENT, Action.READ),
        (Resource.ENROLMENT, Action.READ),
        (Resource.NOTE, Action.READ), (Resource.NOTE, Action.CREATE),
        (Resource.AI_SESSION, Action.CREATE), (Resource.AI_SESSION, Action.READ),
    }),
    Role.PARENT: frozenset({
        (Resource.ENROLMENT, Action.READ), (Resource.CERTIFICATE, Action.READ),
        (Resource.NOTE, Action.READ), (Resource.NOTE, Action.CREATE),
    }),
    Role.AUDITOR: frozenset({
        (Resource.AUDIT_LOG, Action.READ),
        (Resource.REPORT, Action.READ), (Resource.REPORT, Action.EXPORT),
    }),
    Role.COMPLIANCE_OFFICER: frozenset({
        (Resource.NOTE, Action.READ), (Resource.AUDIT_LOG, Action.READ),
    }),
    Role.SUPPORT_AGENT: frozenset({
        (Resource.USER, Action.READ),
        (Resource.NOTE, Action.READ), (Resource.NOTE, Action.CREATE),
    }),
}


def has_grant(role, resource, action) -> bool:
    try:
        Role(role); Resource(resource); Action(action)
    except ValueError:
        return False
    return (resource, action) in ROLE_BASE_GRANTS.get(role, frozenset())
