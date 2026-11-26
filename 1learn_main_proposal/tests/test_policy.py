import dataclasses

from _helpers import *


class TestInputHandling(unittest.TestCase):
    def setUp(self):
        self.ia = P(Role.INSTITUTION_ADMIN, (I1,))
        self.course = T(Resource.COURSE, CH_I1)

    def test_string_inputs_are_coerced(self):
        self.assertTrue(can(self.ia, "course", "read", self.course, now=NOW))

    def test_unknown_resource_and_action(self):
        self.assertEqual(ev(self.ia, "bogus", "read", self.course).code, DecisionCode.DENY_UNKNOWN_RESOURCE)
        self.assertEqual(ev(self.ia, "course", "bogus", self.course).code, DecisionCode.DENY_UNKNOWN_ACTION)
        self.assertEqual(ev(self.ia, None, None, self.course).code, DecisionCode.DENY_UNKNOWN_RESOURCE)

    def test_naive_clock_denied(self):
        d = evaluate(self.ia, Resource.COURSE, Action.READ, self.course, now=datetime(2026, 1, 1))
        self.assertEqual(d.code, DecisionCode.DENY_INVALID_INPUT)

    def test_non_principal_denied(self):
        for bad in (None, "admin", {"role": "global_super_admin"}, object()):
            self.assertEqual(ev(bad, Resource.COURSE, Action.READ, self.course).code,
                             DecisionCode.DENY_INVALID_PRINCIPAL)

    def test_missing_and_mismatched_target(self):
        self.assertEqual(ev(self.ia, Resource.COURSE, Action.READ, None).code, DecisionCode.DENY_MISSING_TARGET)
        self.assertEqual(ev(self.ia, Resource.COURSE, Action.READ, object()).code, DecisionCode.DENY_MISSING_TARGET)
        self.assertEqual(ev(self.ia, Resource.COURSE, Action.READ, T(Resource.LESSON, CH_I1)).code,
                         DecisionCode.DENY_TARGET_MISMATCH)

    def test_unverified_or_malformed_chain_denied_and_concealed(self):
        unverified = TargetContext(Resource.COURSE, CH_I1)  # chain_verified defaults False
        d = ev(self.ia, Resource.COURSE, Action.READ, unverified)
        self.assertEqual(d.code, DecisionCode.DENY_UNVERIFIED_TARGET)
        self.assertEqual(d.client_message, "Not found")
        for chain in ((), [GLOBAL_N, KE, I1], (I1, KE)):
            bad = TargetContext(Resource.COURSE, chain, chain_verified=True)
            self.assertEqual(ev(self.ia, Resource.COURSE, Action.READ, bad).code,
                             DecisionCode.DENY_UNVERIFIED_TARGET)

    def test_internal_error_fails_closed(self):
        from unittest import mock
        with mock.patch("policy_engine.policy._evaluate", side_effect=RuntimeError("boom")):
            d = ev(self.ia, Resource.COURSE, Action.READ, self.course)
        self.assertFalse(d.allowed)
        self.assertEqual(d.code, DecisionCode.DENY_INTERNAL_ERROR)


class TestGates(unittest.TestCase):
    def test_allow_path(self):
        d = ev(P(Role.INSTITUTION_ADMIN, (I1,)), Resource.COURSE, Action.READ, T(Resource.COURSE, CH_I1))
        self.assertTrue(d.allowed)
        self.assertEqual((d.grant_ok, d.scope_ok, d.context_ok), (True, True, True))
        self.assertEqual(d.grant_source, "role")
        self.assertEqual(d.policy_version, POLICY_VERSION)
        self.assertEqual(d.client_message, "OK")

    def test_no_grant(self):
        d = ev(P(Role.STUDENT, (ScopeNode(Scope.SELF, "u-1"),)), Resource.COURSE, Action.DELETE,
               T(Resource.COURSE, CH_I1, member_ids=frozenset({"u-1"})))
        self.assertEqual(d.code, DecisionCode.DENY_NO_GRANT)
        self.assertFalse(d.grant_ok)

    def test_out_of_scope_is_concealed(self):
        d = ev(P(Role.INSTITUTION_ADMIN, (I1,)), Resource.COURSE, Action.READ, T(Resource.COURSE, CH_I2))
        self.assertEqual(d.code, DecisionCode.DENY_OUT_OF_SCOPE)
        self.assertTrue(d.conceal_existence)
        self.assertEqual(d.client_message, "Not found")
        self.assertTrue(d.grant_ok)
        self.assertFalse(d.scope_ok)

    def test_condition_failure_is_not_concealed(self):
        d = ev(P(Role.INSTITUTION_ADMIN, (I1,), account_active=False), Resource.COURSE, Action.READ,
               T(Resource.COURSE, CH_I1))
        self.assertEqual(d.code, DecisionCode.DENY_CONDITION)
        self.assertIn("account_active", d.missing_conditions)
        self.assertEqual(d.client_message, "Access denied")

    def test_default_principal_is_denied(self):
        p = Principal("u-1", Role.INSTITUTION_ADMIN, (I1,))  # fail-closed defaults
        self.assertFalse(can(p, Resource.COURSE, Action.READ, T(Resource.COURSE, CH_I1), now=NOW))

    def test_unverified_account_denied(self):
        p = P(Role.INSTITUTION_ADMIN, (I1,), account_verified=False)
        self.assertFalse(can(p, Resource.COURSE, Action.READ, T(Resource.COURSE, CH_I1), now=NOW))

    def test_role_anchor_levels_are_enforced(self):
        # A student given a GLOBAL anchor must gain nothing from it.
        p = P(Role.STUDENT, (GLOBAL_N,), uid="stu-1")
        self.assertEqual(ev(p, Resource.COURSE, Action.READ, T(Resource.COURSE, CH_I1)).code,
                         DecisionCode.DENY_OUT_OF_SCOPE)

    def test_student_enrolment_scope(self):
        stu = P(Role.STUDENT, (ScopeNode(Scope.SELF, "stu-1"),), uid="stu-1")
        enrolled = T(Resource.COURSE, CH_CO1, member_ids=frozenset({"stu-1"}))
        other = T(Resource.COURSE, CH_CO1, member_ids=frozenset({"stu-9"}))
        self.assertTrue(can(stu, Resource.COURSE, Action.READ, enrolled, now=NOW))
        self.assertFalse(can(stu, Resource.COURSE, Action.READ, other, now=NOW))

    def test_decision_is_immutable(self):
        d = ev(P(Role.INSTITUTION_ADMIN, (I1,)), Resource.COURSE, Action.READ, T(Resource.COURSE, CH_I1))
        with self.assertRaises(dataclasses.FrozenInstanceError):
            d.allowed = False

    def test_principal_is_immutable(self):
        p = P(Role.STUDENT, ())
        with self.assertRaises(dataclasses.FrozenInstanceError):
            p.role = Role.GLOBAL_SUPER_ADMIN


if __name__ == "__main__":
    unittest.main()
