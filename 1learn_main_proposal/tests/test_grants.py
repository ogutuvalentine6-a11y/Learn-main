from _helpers import *


class TestGrants(unittest.TestCase):
    def test_every_role_has_grants_and_scope_levels(self):
        for role in Role:
            self.assertIn(role, ROLE_BASE_GRANTS, role)
            self.assertIn(role, ROLE_SCOPE_LEVELS, role)

    def test_grants_only_contain_valid_pairs(self):
        for role, pairs in ROLE_BASE_GRANTS.items():
            for res, act in pairs:
                self.assertIsInstance(res, Resource)
                self.assertIsInstance(act, Action)

    def test_nobody_has_impersonate_by_role(self):
        for role in Role:
            for res in Resource:
                self.assertFalse(has_base_grant(role, res, Action.IMPERSONATE), (role, res))

    def test_nobody_can_write_audit_log_by_role(self):
        for role in Role:
            for act in (Action.CREATE, Action.UPDATE, Action.DELETE):
                self.assertFalse(has_base_grant(role, Resource.AUDIT_LOG, act), (role, act))

    def test_global_super_admin_has_no_base_grant_on_protected_data(self):
        for res in (Resource.ASSESSMENT, Resource.ENROLMENT, Resource.CERTIFICATE,
                    Resource.STUDENT_RECORD, Resource.AI_SESSION):
            for act in Action:
                self.assertFalse(has_base_grant(Role.GLOBAL_SUPER_ADMIN, res, act), (res, act))

    def test_student_cannot_delete_or_publish_courses(self):
        self.assertFalse(has_base_grant(Role.STUDENT, Resource.COURSE, Action.DELETE))
        self.assertFalse(has_base_grant(Role.STUDENT, Resource.COURSE, Action.PUBLISH))

    def test_unknown_role_has_no_grant(self):
        self.assertFalse(has_base_grant("nonexistent", Resource.COURSE, Action.READ))

    def test_teacher_mirrors_lecturer(self):
        self.assertEqual(ROLE_BASE_GRANTS[Role.TEACHER], ROLE_BASE_GRANTS[Role.LECTURER])

    def test_audit_log_writes_are_non_delegable(self):
        for act in (Action.CREATE, Action.UPDATE, Action.DELETE):
            self.assertIn((Resource.AUDIT_LOG, act), NON_DELEGABLE)


if __name__ == "__main__":
    unittest.main()
