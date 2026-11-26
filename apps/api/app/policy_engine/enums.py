from __future__ import annotations
from enum import Enum


class Scope(str, Enum):
    GLOBAL = "global"
    REGION = "region"
    COUNTRY = "country"
    COUNTY = "county"
    INSTITUTION = "institution"
    CAMPUS = "campus"
    DEPARTMENT = "department"
    COURSE = "course"
    SELF = "self"


class Role(str, Enum):
    GLOBAL_SUPER_ADMIN = "global_super_admin"
    PLATFORM_ADMIN = "platform_admin"
    REGIONAL_ADMIN = "regional_admin"
    COUNTRY_ADMIN = "country_admin"
    INSTITUTION_ADMIN = "institution_admin"
    CAMPUS_ADMIN = "campus_admin"
    DEPARTMENT_ADMIN = "department_admin"
    LECTURER = "lecturer"
    TEACHER = "teacher"
    STUDENT = "student"
    PARENT = "parent"
    LIBRARIAN = "librarian"
    MODERATOR = "moderator"
    SUPPORT_AGENT = "support_agent"
    AUDITOR = "auditor"
    COMPLIANCE_OFFICER = "compliance_officer"


class Resource(str, Enum):
    USER = "user"
    INSTITUTION = "institution"
    CAMPUS = "campus"
    DEPARTMENT = "department"
    PROGRAMME = "programme"
    COURSE = "course"
    LESSON = "lesson"
    LIBRARY_ITEM = "library_item"
    ASSESSMENT = "assessment"
    ENROLMENT = "enrolment"
    CERTIFICATE = "certificate"
    STUDENT_RECORD = "student_record"
    NOTE = "note"
    TASK = "task"
    WORKFLOW = "workflow"
    AUDIT_LOG = "audit_log"
    AI_SESSION = "ai_session"
    INTEGRATION = "integration"
    SETTINGS = "settings"
    REPORT = "report"
    ACCESS_POLICY = "access_policy"
    SUPPORT_TICKET = "support_ticket"


class Action(str, Enum):
    READ = "read"
    LIST = "list"
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    APPROVE = "approve"
    PUBLISH = "publish"
    SHARE = "share"
    EXPORT = "export"
    IMPERSONATE = "impersonate"


class Sensitivity(str, Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    SENSITIVE = "sensitive"
    HIGHLY_SENSITIVE = "highly_sensitive"


class NoteVisibility(str, Enum):
    PERSONAL = "personal"
    SHARED = "shared"
    CLASS = "class"
    TEAM = "team"
    DEPARTMENT = "department"
    INSTITUTION = "institution"
    CAMPUS = "campus"
    REGIONAL = "regional"
    GLOBAL_ADMIN = "global_admin"
    RESTRICTED_COMPLIANCE = "restricted_compliance"


class Purpose(str, Enum):
    ROUTINE = "routine"
    USER_SUPPORT = "user_support"
    COMPLIANCE_INVESTIGATION = "compliance_investigation"
    LEGAL_HOLD = "legal_hold"
    AUDIT = "audit"
    INCIDENT_RESPONSE = "incident_response"


class MFA(str, Enum):
    NONE = "none"
    TOTP = "totp"
    HARDWARE = "hardware"
