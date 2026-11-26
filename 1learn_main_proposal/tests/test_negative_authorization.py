from _helpers import *


class TestDefaultDenySweep(unittest.TestCase):
    def test_every_ungranted_combination_is_denied(self):
        anchors = (GLOBAL_N, KE, I1, C1, D1, CO1, ScopeNode(Scope.SELF, "u-x"))
        checked = 0
        for role in Role:
            p = P(role, anchors, uid="u-x", mfa=MFA.HARDWARE, purpose=Purpose.AUDIT)
            for res in Resource:
                tgt = T(res, CH_CO1, owner_id="u-x")
                for act in Action:
                    if has_base_grant(role, res, act):
                        continue
                    checked += 1
                    d = ev(p, res, act, tgt)
                    if d.allowed or d.code is not DecisionCode.DENY_NO_GRANT:
                        self.fail(f"not default-deny: {role.value} {res.value} {act.value} -> {d.code}")
        self.assertGreater(checked, 2500)


class TestObjectLevelAuthorization(unittest.TestCase):
    def test_student_cannot_read_another_students_record(self):
        stu = P(Role.STUDENT, (ScopeNode(Scope.SELF, "stu-1"),), uid="stu-1")
        rec = T(Resource.STUDENT_RECORD, CH_I1, owner_id="stu-2", sensitivity=Sensitivity.SENSITIVE)
        self.assertEqual(ev(stu, Resource.STUDENT_RECORD, Action.READ, rec).code, DecisionCode.DENY_OUT_OF_SCOPE)

    def test_student_can_read_own_sensitive_record_when_fresh(self):
        stu = P(Role.STUDENT, (ScopeNode(Scope.SELF, "stu-1"),), uid="stu-1")
        rec = T(Resource.STUDENT_RECORD, CH_I1, owner_id="stu-1", sensitivity=Sensitivity.SENSITIVE)
        self.assertTrue(ev(stu, Resource.STUDENT_RECORD, Action.READ, rec).allowed)
        stale = P(Role.STUDENT, (ScopeNode(Scope.SELF, "stu-1"),), uid="stu-1", session_age_seconds=99999)
        d = ev(stale, Resource.STUDENT_RECORD, Action.READ, rec)
        self.assertIn("fresh_session", d.missing_conditions)

    def test_institution_admin_sensitive_record_needs_strong_mfa(self):
        rec = T(Resource.STUDENT_RECORD, CH_I1, owner_id="stu-1", sensitivity=Sensitivity.SENSITIVE)
        weak = ev(P(Role.INSTITUTION_ADMIN, (I1,)), Resource.STUDENT_RECORD, Action.READ, rec)
        self.assertIn("strong_mfa", weak.missing_conditions)
        strong = ev(P(Role.INSTITUTION_ADMIN, (I1,), mfa=MFA.TOTP), Resource.STUDENT_RECORD, Action.READ, rec)
        self.assertTrue(strong.allowed)

    def test_separation_of_duties_on_approval(self):
        ia = P(Role.INSTITUTION_ADMIN, (I1,), uid="u-ia1")
        own = T(Resource.LIBRARY_ITEM, CH_I1, owner_id="u-ia1")
        d = ev(ia, Resource.LIBRARY_ITEM, Action.APPROVE, own)
        self.assertIn("separation_of_duties", d.missing_conditions)
        theirs = T(Resource.LIBRARY_ITEM, CH_I1, owner_id="u-lib")
        self.assertTrue(ev(ia, Resource.LIBRARY_ITEM, Action.APPROVE, theirs).allowed)


class TestParentAccess(unittest.TestCase):
    def setUp(self):
        self.parent = P(Role.PARENT, (ScopeNode(Scope.SELF, "par-1"),), uid="par-1")

    def rec(self, **kw):
        return T(Resource.STUDENT_RECORD, CH_I1, owner_id="child-1", sensitivity=Sensitivity.SENSITIVE, **kw)

    def test_no_relationship_is_denied(self):
        self.assertEqual(ev(self.parent, Resource.STUDENT_RECORD, Action.READ, self.rec()).code,
                         DecisionCode.DENY_OUT_OF_SCOPE)

    def test_relationship_without_consent_is_denied(self):
        d = ev(self.parent, Resource.STUDENT_RECORD, Action.READ, self.rec(guardian_ids=frozenset({"par-1"})))
        self.assertEqual(d.code, DecisionCode.DENY_CONDITION)
        self.assertEqual(d.missing_conditions, ("guardian_consent",))

    def test_relationship_with_consent_is_allowed(self):
        tgt = self.rec(guardian_ids=frozenset({"par-1"}), guardian_consent=True)
        self.assertTrue(ev(self.parent, Resource.STUDENT_RECORD, Action.READ, tgt).allowed)

    def test_parent_cannot_modify(self):
        tgt = self.rec(guardian_ids=frozenset({"par-1"}), guardian_consent=True)
        self.assertEqual(ev(self.parent, Resource.STUDENT_RECORD, Action.UPDATE, tgt).code,
                         DecisionCode.DENY_NO_GRANT)


class TestNotePrivacy(unittest.TestCase):
    def note(self, vis, owner="stu-1", chain=CH_CO1, **kw):
        return T(Resource.NOTE, chain, owner_id=owner, note_visibility=vis, **kw)

    def test_lecturer_cannot_read_private_student_note(self):
        lec = P(Role.LECTURER, (CO1,), uid="lec-1")
        d = ev(lec, Resource.NOTE, Action.READ, self.note(NoteVisibility.PERSONAL))
        self.assertIn("note_owner", d.missing_conditions)

    def test_institution_admin_cannot_read_personal_lecturer_note(self):
        ia = P(Role.INSTITUTION_ADMIN, (I1,))
        self.assertFalse(can(ia, Resource.NOTE, Action.READ,
                             self.note(NoteVisibility.PERSONAL, owner="lec-1", chain=CH_I1), now=NOW))

    def test_owner_can_read_and_edit_own_personal_note(self):
        stu = P(Role.STUDENT, (ScopeNode(Scope.SELF, "stu-1"),), uid="stu-1")
        n = self.note(NoteVisibility.PERSONAL, chain=CH_I1)
        self.assertTrue(can(stu, Resource.NOTE, Action.READ, n, now=NOW))
        self.assertTrue(can(stu, Resource.NOTE, Action.UPDATE, n, now=NOW))

    def test_shared_note_readable_by_audience_but_not_editable(self):
        lec = P(Role.LECTURER, (CO1,), uid="lec-1")
        n = self.note(NoteVisibility.SHARED, shared_with=frozenset({"lec-1"}))
        self.assertTrue(can(lec, Resource.NOTE, Action.READ, n, now=NOW))
        self.assertFalse(can(lec, Resource.NOTE, Action.UPDATE, n, now=NOW))

    def test_shared_note_not_readable_outside_audience(self):
        lec = P(Role.LECTURER, (CO1,), uid="lec-2")
        n = self.note(NoteVisibility.SHARED, shared_with=frozenset({"lec-1"}))
        self.assertFalse(can(lec, Resource.NOTE, Action.READ, n, now=NOW))

    def test_unknown_visibility_denied(self):
        ia = P(Role.INSTITUTION_ADMIN, (I1,))
        d = ev(ia, Resource.NOTE, Action.READ, self.note(None, chain=CH_I1))
        self.assertIn("note_visibility_known", d.missing_conditions)

    def test_institution_note_readable_by_staff_of_that_institution_only(self):
        n = self.note(NoteVisibility.INSTITUTION, owner="u-other", chain=CH_I1)
        self.assertTrue(can(P(Role.INSTITUTION_ADMIN, (I1,)), Resource.NOTE, Action.READ, n, now=NOW))
        self.assertFalse(can(P(Role.INSTITUTION_ADMIN, (I2,)), Resource.NOTE, Action.READ, n, now=NOW))

    def test_compliance_note_needs_officer_mfa_purpose_fresh_session(self):
        n = self.note(NoteVisibility.RESTRICTED_COMPLIANCE, owner="u-co", chain=(GLOBAL_N,))
        co = P(Role.COMPLIANCE_OFFICER, (GLOBAL_N,), uid="u-co2", mfa=MFA.TOTP, purpose=Purpose.AUDIT)
        self.assertTrue(can(co, Resource.NOTE, Action.READ, n, now=NOW))
        no_mfa = P(Role.COMPLIANCE_OFFICER, (GLOBAL_N,), uid="u-co2", purpose=Purpose.AUDIT)
        self.assertFalse(can(no_mfa, Resource.NOTE, Action.READ, n, now=NOW))


if __name__ == "__main__":
    unittest.main()
