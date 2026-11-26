from _helpers import *


class TestScopeNode(unittest.TestCase):
    def test_rejects_bad_ids(self):
        for bad in ("*", "", "a b", "../x", "x/y", "x" * 200, None, 5, "'; DROP"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    ScopeNode(Scope.INSTITUTION, bad)

    def test_rejects_non_scope(self):
        with self.assertRaises(ValueError):
            ScopeNode("institution", "i1")

    def test_accepts_uuid_like_ids(self):
        ScopeNode(Scope.INSTITUTION, "3f2b8c1e-aaaa-bbbb-cccc-1234567890ab")


class TestChains(unittest.TestCase):
    def test_valid_chains(self):
        for chain in (CH_I1, CH_C1, CH_D1, CH_CO1, (GLOBAL_N,)):
            self.assertTrue(chain_is_well_formed(chain))

    def test_invalid_chains(self):
        for chain in ((), [], None, "x", (I1, KE), (I1, I1), (I1, I2), list(CH_I1),
                      (GLOBAL_N, ScopeNode(Scope.SELF, "u1"))):
            with self.subTest(chain=chain):
                self.assertFalse(chain_is_well_formed(chain))


class TestAnchorMatches(unittest.TestCase):
    def test_node_in_chain(self):
        t = T(Resource.COURSE, CH_C1)
        self.assertTrue(anchor_matches(I1, t, "u1"))
        self.assertTrue(anchor_matches(C1, t, "u1"))
        self.assertFalse(anchor_matches(I2, t, "u1"))
        self.assertFalse(anchor_matches(C2, t, "u1"))

    def test_self_anchor_requires_relationship(self):
        me = ScopeNode(Scope.SELF, "u1")
        self.assertTrue(anchor_matches(me, T(Resource.NOTE, CH_I1, owner_id="u1"), "u1"))
        self.assertTrue(anchor_matches(me, T(Resource.COURSE, CH_I1, member_ids=frozenset({"u1"})), "u1"))
        self.assertTrue(anchor_matches(me, T(Resource.STUDENT_RECORD, CH_I1, guardian_ids=frozenset({"u1"})), "u1"))
        self.assertFalse(anchor_matches(me, T(Resource.NOTE, CH_I1, owner_id="u2"), "u1"))

    def test_self_anchor_for_another_user_never_matches(self):
        other = ScopeNode(Scope.SELF, "u2")
        self.assertFalse(anchor_matches(other, T(Resource.NOTE, CH_I1, owner_id="u2"), "u1"))


class TestPrincipalAndGrantValidation(unittest.TestCase):
    def test_principal_defaults_fail_closed(self):
        p = Principal("u-1", Role.STUDENT, ())
        self.assertFalse(p.account_active)
        self.assertFalse(p.account_verified)

    def test_principal_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            Principal("bad id", Role.STUDENT, ())
        with self.assertRaises(ValueError):
            Principal("u-1", "student", ())
        with self.assertRaises(ValueError):
            Principal("u-1", Role.STUDENT, [I1])
        with self.assertRaises(ValueError):
            Principal("u-1", Role.STUDENT, (), session_age_seconds=True)
        with self.assertRaises(ValueError):
            Principal("u-1", Role.STUDENT, (), session_age_seconds=-1)

    def test_grant_validation(self):
        with self.assertRaises(ValueError):
            Grant("g-1", Resource.COURSE, Action.READ, I1, "u-sec", datetime(2030, 1, 1))  # naive
        with self.assertRaises(ValueError):
            GR(Resource.COURSE, Action.READ, ScopeNode(Scope.SELF, "u1"))
        with self.assertRaises(ValueError):
            GR(Resource.COURSE, Action.READ, I1, approver="bad id")


if __name__ == "__main__":
    unittest.main()
