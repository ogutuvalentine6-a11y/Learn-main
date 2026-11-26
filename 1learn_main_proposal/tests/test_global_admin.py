from _helpers import *

REC = lambda **kw: T(Resource.STUDENT_RECORD, CH_I1, sensitivity=Sensitivity.HIGHLY_SENSITIVE,
                     owner_id="stu-1", **kw)


def gsa(**kw):
    kw.setdefault("mfa", MFA.TOTP)
    return P(Role.GLOBAL_SUPER_ADMIN, (GLOBAL_N,), uid="u-gsa", **kw)


class TestGlobalAdminNoBypass(unittest.TestCase):
    def test_can_manage_authorised_global_functions(self):
        for res, chain in ((Resource.INSTITUTION, CH_I1), (Resource.USER, CH_I2), (Resource.SETTINGS, (GLOBAL_N,))):
            self.assertTrue(can(gsa(), res, Action.READ, T(res, chain), now=NOW), res)

    def test_suspended_tenant_does_not_block_platform_admin(self):
        self.assertTrue(can(gsa(), Resource.INSTITUTION, Action.READ,
                            T(Resource.INSTITUTION, CH_I1, tenant_active=False), now=NOW))

    def test_global_scope_without_grant_is_denied(self):
        for res in (Resource.STUDENT_RECORD, Resource.ASSESSMENT, Resource.ENROLMENT,
                    Resource.CERTIFICATE, Resource.AI_SESSION):
            d = ev(gsa(), res, Action.READ, T(res, CH_I1, owner_id="stu-1"))
            self.assertEqual(d.code, DecisionCode.DENY_NO_GRANT, res)

    def test_global_admin_without_anchor_is_denied(self):
        p = P(Role.GLOBAL_SUPER_ADMIN, (), uid="u-gsa", mfa=MFA.TOTP)
        self.assertEqual(ev(p, Resource.INSTITUTION, Action.READ, T(Resource.INSTITUTION, CH_I1)).code,
                         DecisionCode.DENY_OUT_OF_SCOPE)

    def test_grant_for_wrong_scope_is_denied(self):
        g = GR(Resource.STUDENT_RECORD, Action.READ, I2, purpose=Purpose.COMPLIANCE_INVESTIGATION)
        p = gsa(grants=(g,), purpose=Purpose.COMPLIANCE_INVESTIGATION)
        self.assertEqual(ev(p, Resource.STUDENT_RECORD, Action.READ, REC()).code, DecisionCode.DENY_OUT_OF_SCOPE)

    def test_grant_without_mfa_or_purpose_is_denied(self):
        g = GR(Resource.STUDENT_RECORD, Action.READ, I1, purpose=Purpose.COMPLIANCE_INVESTIGATION)
        p = P(Role.GLOBAL_SUPER_ADMIN, (GLOBAL_N,), uid="u-gsa", grants=(g,))  # no MFA, no purpose
        d = ev(p, Resource.STUDENT_RECORD, Action.READ, REC())
        self.assertEqual(d.code, DecisionCode.DENY_CONDITION)
        for needed in ("strong_mfa", "explicit_purpose", "grant_purpose_match"):
            self.assertIn(needed, d.missing_conditions)

    def test_full_authorisation_allows_with_audit_fields(self):
        g = GR(Resource.STUDENT_RECORD, Action.READ, I1, purpose=Purpose.COMPLIANCE_INVESTIGATION)
        p = gsa(grants=(g,), purpose=Purpose.COMPLIANCE_INVESTIGATION)
        d = ev(p, Resource.STUDENT_RECORD, Action.READ, REC())
        self.assertTrue(d.allowed)
        self.assertEqual((d.grant_source, d.grant_id), ("runtime", "g-1"))

    def test_stale_session_denied_for_sensitive_data(self):
        g = GR(Resource.STUDENT_RECORD, Action.READ, I1, purpose=Purpose.COMPLIANCE_INVESTIGATION)
        p = gsa(grants=(g,), purpose=Purpose.COMPLIANCE_INVESTIGATION, session_age_seconds=99999)
        d = ev(p, Resource.STUDENT_RECORD, Action.READ, REC())
        self.assertEqual(d.code, DecisionCode.DENY_CONDITION)
        self.assertIn("fresh_session", d.missing_conditions)

    def test_expired_revoked_self_approved_and_wrong_action_grants(self):
        base = dict(purpose=Purpose.COMPLIANCE_INVESTIGATION)
        cases = {
            "expired": (GR(Resource.STUDENT_RECORD, Action.READ, I1, **base), NOW + timedelta(hours=2)),
            "revoked": (GR(Resource.STUDENT_RECORD, Action.READ, I1, revoked=True, **base), NOW),
            "self_approved": (GR(Resource.STUDENT_RECORD, Action.READ, I1, approver="u-gsa", **base), NOW),
            "wrong_action": (GR(Resource.STUDENT_RECORD, Action.EXPORT, I1, **base), NOW),
        }
        for name, (g, when) in cases.items():
            with self.subTest(name):
                p = gsa(grants=(g,), purpose=Purpose.COMPLIANCE_INVESTIGATION)
                self.assertEqual(ev(p, Resource.STUDENT_RECORD, Action.READ, REC(), now=when).code,
                                 DecisionCode.DENY_NO_GRANT)

    def test_audit_log_cannot_be_modified_even_with_grant(self):
        for act in (Action.CREATE, Action.UPDATE, Action.DELETE):
            g = GR(Resource.AUDIT_LOG, act, GLOBAL_N)
            p = gsa(grants=(g,))
            self.assertEqual(ev(p, Resource.AUDIT_LOG, act, T(Resource.AUDIT_LOG, (GLOBAL_N,))).code,
                             DecisionCode.DENY_NO_GRANT)

    def test_nobody_can_impersonate_without_grant(self):
        for role in Role:
            p = P(role, (GLOBAL_N,), mfa=MFA.HARDWARE, purpose=Purpose.USER_SUPPORT)
            self.assertEqual(ev(p, Resource.USER, Action.IMPERSONATE, T(Resource.USER, CH_I1)).code,
                             DecisionCode.DENY_NO_GRANT, role)

    def test_impersonation_needs_grant_purpose_mfa(self):
        g = GR(Resource.USER, Action.IMPERSONATE, I1, purpose=Purpose.USER_SUPPORT)
        tgt = T(Resource.USER, CH_I1, owner_id="stu-1")
        ok = gsa(grants=(g,), purpose=Purpose.USER_SUPPORT)
        self.assertTrue(ev(ok, Resource.USER, Action.IMPERSONATE, tgt).allowed)
        no_mfa = gsa(grants=(g,), purpose=Purpose.USER_SUPPORT, mfa=MFA.NONE)
        self.assertFalse(ev(no_mfa, Resource.USER, Action.IMPERSONATE, tgt).allowed)
        wrong_purpose = gsa(grants=(g,), purpose=Purpose.AUDIT)
        self.assertFalse(ev(wrong_purpose, Resource.USER, Action.IMPERSONATE, tgt).allowed)


class TestGlobalAdminAndNotes(unittest.TestCase):
    def test_cannot_read_personal_note(self):
        note = T(Resource.NOTE, CH_I1, owner_id="stu-1", note_visibility=NoteVisibility.PERSONAL)
        d = ev(gsa(), Resource.NOTE, Action.READ, note)
        self.assertEqual(d.code, DecisionCode.DENY_CONDITION)
        self.assertIn("note_owner", d.missing_conditions)

    def test_runtime_grant_cannot_unlock_personal_note(self):
        note = T(Resource.NOTE, CH_I1, owner_id="stu-1", note_visibility=NoteVisibility.PERSONAL)
        p = gsa(grants=(GR(Resource.NOTE, Action.READ, GLOBAL_N),))
        self.assertFalse(can(p, Resource.NOTE, Action.READ, note, now=NOW))

    def test_can_read_global_admin_note(self):
        note = T(Resource.NOTE, (GLOBAL_N,), owner_id="u-other", note_visibility=NoteVisibility.GLOBAL_ADMIN)
        self.assertTrue(can(gsa(), Resource.NOTE, Action.READ, note, now=NOW))

    def test_cannot_read_restricted_compliance_note(self):
        note = T(Resource.NOTE, (GLOBAL_N,), owner_id="u-co",
                 note_visibility=NoteVisibility.RESTRICTED_COMPLIANCE)
        d = ev(gsa(purpose=Purpose.AUDIT), Resource.NOTE, Action.READ, note)
        self.assertEqual(d.code, DecisionCode.DENY_CONDITION)
        self.assertIn("compliance_authorisation", d.missing_conditions)


if __name__ == "__main__":
    unittest.main()
