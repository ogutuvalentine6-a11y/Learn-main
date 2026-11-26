from _helpers import *


class TestHierarchyIsolation(unittest.TestCase):
    def test_institution_admin_cannot_cross_tenants(self):
        ia1 = P(Role.INSTITUTION_ADMIN, (I1,))
        for res in (Resource.COURSE, Resource.USER, Resource.CAMPUS, Resource.STUDENT_RECORD):
            tgt = T(res, CH_I2, owner_id="x-1")
            self.assertEqual(ev(ia1, res, Action.READ, tgt).code, DecisionCode.DENY_OUT_OF_SCOPE, res)
            self.assertTrue(can(ia1, res, Action.READ,
                                T(res, CH_I1, owner_id="x-1"), now=NOW) or res is Resource.STUDENT_RECORD)

    def test_campus_admin_limited_to_own_campus(self):
        ca = P(Role.CAMPUS_ADMIN, (C1,))
        self.assertTrue(can(ca, Resource.COURSE, Action.READ, T(Resource.COURSE, CH_C1), now=NOW))
        self.assertFalse(can(ca, Resource.COURSE, Action.READ, T(Resource.COURSE, CH_C2), now=NOW))
        self.assertTrue(can(ca, Resource.DEPARTMENT, Action.READ, T(Resource.DEPARTMENT, CH_D1), now=NOW))

    def test_institution_does_not_imply_campus_peers(self):
        ca = P(Role.CAMPUS_ADMIN, (C1,))
        self.assertFalse(can(ca, Resource.COURSE, Action.READ, T(Resource.COURSE, CH_I1), now=NOW))  # parent level

    def test_department_admin_limited_to_own_department(self):
        da = P(Role.DEPARTMENT_ADMIN, (D1,))
        self.assertTrue(can(da, Resource.COURSE, Action.READ, T(Resource.COURSE, CH_D1), now=NOW))
        self.assertFalse(can(da, Resource.COURSE, Action.READ, T(Resource.COURSE, CH_D2), now=NOW))

    def test_country_admin_limited_to_country(self):
        ca = P(Role.COUNTRY_ADMIN, (KE,))
        self.assertTrue(can(ca, Resource.INSTITUTION, Action.READ, T(Resource.INSTITUTION, CH_I1), now=NOW))
        self.assertFalse(can(ca, Resource.INSTITUTION, Action.READ, T(Resource.INSTITUTION, CH_I3), now=NOW))

    def test_lecturer_limited_to_assigned_course(self):
        lec = P(Role.LECTURER, (CO1,), uid="lec-1")
        self.assertTrue(can(lec, Resource.LESSON, Action.READ, T(Resource.LESSON, CH_CO1), now=NOW))
        self.assertFalse(can(lec, Resource.LESSON, Action.READ, T(Resource.LESSON, CH_CO2), now=NOW))
        self.assertFalse(can(lec, Resource.STUDENT_RECORD, Action.READ,
                             T(Resource.STUDENT_RECORD, CH_CO1, owner_id="stu-1"), now=NOW))

    def test_suspended_institution_denies_its_staff(self):
        ia = P(Role.INSTITUTION_ADMIN, (I1,))
        d = ev(ia, Resource.COURSE, Action.READ, T(Resource.COURSE, CH_I1, tenant_active=False))
        self.assertEqual(d.code, DecisionCode.DENY_CONDITION)
        self.assertIn("tenant_active", d.missing_conditions)

    def test_forged_unverified_chain_is_denied(self):
        ia2 = P(Role.INSTITUTION_ADMIN, (I2,))
        forged = TargetContext(Resource.COURSE, CH_I2)  # looks in-scope, but not DB-verified
        self.assertFalse(can(ia2, Resource.COURSE, Action.READ, forged, now=NOW))

    def test_student_cannot_see_other_students_course(self):
        stu = P(Role.STUDENT, (ScopeNode(Scope.SELF, "stu-1"),), uid="stu-1")
        self.assertFalse(can(stu, Resource.COURSE, Action.READ,
                             T(Resource.COURSE, CH_CO1, member_ids=frozenset({"stu-2"})), now=NOW))


class TestQueryScope(unittest.TestCase):
    def test_institution_admin_gets_tenant_anchor(self):
        qs = query_scope(P(Role.INSTITUTION_ADMIN, (I1,)), Resource.COURSE, Action.LIST, now=NOW)
        self.assertTrue(qs.allowed)
        self.assertEqual(qs.anchors, (I1,))
        self.assertIsNone(qs.self_user_id)

    def test_student_gets_self_filter(self):
        qs = query_scope(P(Role.STUDENT, (ScopeNode(Scope.SELF, "stu-1"),), uid="stu-1"),
                         Resource.COURSE, Action.LIST, now=NOW)
        self.assertTrue(qs.allowed)
        self.assertEqual(qs.self_user_id, "stu-1")
        self.assertEqual(qs.anchors, ())

    def test_global_admin_denied_listing_student_records(self):
        gsa = P(Role.GLOBAL_SUPER_ADMIN, (GLOBAL_N,), mfa=MFA.TOTP)
        self.assertFalse(query_scope(gsa, Resource.STUDENT_RECORD, Action.LIST, now=NOW).allowed)

    def test_runtime_grant_adds_anchor(self):
        g = GR(Resource.STUDENT_RECORD, Action.LIST, I1)
        gsa = P(Role.GLOBAL_SUPER_ADMIN, (GLOBAL_N,), grants=(g,))
        qs = query_scope(gsa, Resource.STUDENT_RECORD, Action.LIST, now=NOW)
        self.assertTrue(qs.allowed)
        self.assertEqual(qs.anchors, (I1,))

    def test_failures_return_denied(self):
        ia = P(Role.INSTITUTION_ADMIN, (I1,))
        self.assertFalse(query_scope(None, Resource.COURSE, Action.LIST, now=NOW).allowed)
        self.assertFalse(query_scope(ia, "bogus", Action.LIST, now=NOW).allowed)
        self.assertFalse(query_scope(ia, Resource.COURSE, "bogus", now=NOW).allowed)
        self.assertFalse(query_scope(ia, Resource.COURSE, Action.LIST, now=datetime(2026, 1, 1)).allowed)
        self.assertFalse(query_scope(P(Role.INSTITUTION_ADMIN, (I1,), account_active=False),
                                     Resource.COURSE, Action.LIST, now=NOW).allowed)

    def test_wrong_level_anchor_yields_nothing(self):
        stu = P(Role.STUDENT, (GLOBAL_N,), uid="stu-1")  # student cannot be anchored globally
        self.assertFalse(query_scope(stu, Resource.COURSE, Action.LIST, now=NOW).allowed)


if __name__ == "__main__":
    unittest.main()
