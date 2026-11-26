# Active FastAPI Route Inventory

> Historical inventory: the current runtime count is 197 operations. This earlier table records 195 router operations plus `/health` and uses a coarse auth classification. See [the Phase 4.2.4 source-derived inventory](./PHASE_4_2_4_ROUTE_AUTH_INVENTORY.md) for all 197 operations and declared dependency classifications; neither inventory proves tenant/object query scoping.

Source: `apps/api/app/routers/`; verified from live OpenAPI at startup. 195 router operations plus `/health`.

| File | Line | Method | Path | Handler | Auth classification |
|---|---:|---|---|---|---|
| academic.py | 46 | POST | `/api/academic/semesters` | `semester_create` | Role/auth dependency |
| academic.py | 75 | GET | `/api/academic/semesters` | `semester_list` | Public |
| academic.py | 91 | GET | `/api/academic/semesters/current` | `semester_current` | Public |
| academic.py | 120 | GET | `/api/academic/semesters/{semester_id}` | `semester_get` | Public |
| academic.py | 128 | PATCH | `/api/academic/semesters/{semester_id}` | `semester_update` | Role/auth dependency |
| academic.py | 161 | POST | `/api/academic/semesters/{semester_id}/activate` | `semester_activate` | Role/auth dependency |
| academic.py | 187 | POST | `/api/academic/semesters/{semester_id}/archive` | `semester_archive` | Role/auth dependency |
| academic.py | 206 | DELETE | `/api/academic/semesters/{semester_id}` | `semester_delete` | Role/auth dependency |
| academic.py | 229 | POST | `/api/academic/calendar/events` | `event_create` | Role/auth dependency |
| academic.py | 267 | GET | `/api/academic/calendar/events` | `event_list` | Public |
| academic.py | 291 | GET | `/api/academic/calendar/events/{event_id}` | `event_get` | Public |
| academic.py | 299 | PATCH | `/api/academic/calendar/events/{event_id}` | `event_update` | Role/auth dependency |
| academic.py | 336 | DELETE | `/api/academic/calendar/events/{event_id}` | `event_delete` | Role/auth dependency |
| admin.py | 31 | GET | `/api/admin-users` | `admin_users` | Role/auth dependency |
| admin.py | 50 | PATCH | `/api/admin-user-update` | `admin_user_update` | Role/auth dependency |
| admin.py | 85 | DELETE | `/api/admin-user-delete` | `admin_user_delete` | Role/auth dependency |
| admin.py | 113 | POST | `/api/admin-assign-staff` | `admin_assign_staff` | Role/auth dependency |
| admin.py | 154 | GET | `/api/admin-logs` | `admin_logs` | Role/auth dependency |
| admin.py | 173 | PATCH | `/api/admin-marks-edit` | `admin_marks_edit` | Role/auth dependency |
| admin.py | 199 | POST | `/api/admin-verify-payment` | `admin_verify_payment` | Role/auth dependency |
| admissions.py | 33 | POST | `/api/admissions/apply` | `apply` | Public |
| admissions.py | 69 | GET | `/api/admissions/check` | `check_status` | Public |
| admissions.py | 87 | GET | `/api/admissions` | `list_applications` | Role/auth dependency |
| admissions.py | 108 | GET | `/api/admissions/{application_id}` | `get_application` | Role/auth dependency |
| admissions.py | 120 | PATCH | `/api/admissions/{application_id}/approve` | `approve` | Role/auth dependency |
| admissions.py | 187 | PATCH | `/api/admissions/{application_id}/reject` | `reject` | Role/auth dependency |
| analytics.py | 36 | GET | `/api/analytics/overview` | `overview` | Role/auth dependency |
| analytics.py | 108 | GET | `/api/analytics/courses` | `course_breakdown` | Role/auth dependency |
| analytics.py | 143 | GET | `/api/analytics/recent` | `recent_activity` | Role/auth dependency |
| analytics.py | 168 | GET | `/api/analytics/student` | `student_analytics` | Role/auth dependency |
| analytics.py | 282 | GET | `/api/analytics/staff` | `staff_analytics` | Role/auth dependency |
| analytics.py | 383 | GET | `/api/analytics/export/{kind}` | `export_csv` | Role/auth dependency |
| assignments.py | 57 | POST | `/api/assignments` | `assignment_create` | Role/auth dependency |
| assignments.py | 100 | GET | `/api/assignments` | `assignment_list` | Role/auth dependency |
| assignments.py | 133 | GET | `/api/assignments/{assignment_id}` | `assignment_detail` | Role/auth dependency |
| assignments.py | 161 | DELETE | `/api/assignments/{assignment_id}` | `assignment_delete` | Role/auth dependency |
| assignments.py | 181 | POST | `/api/assignments/{assignment_id}/submit` | `assignment_submit` | Role/auth dependency |
| assignments.py | 236 | GET | `/api/assignments/{assignment_id}/submissions` | `assignment_submissions` | Role/auth dependency |
| assignments.py | 257 | PATCH | `/api/assignments/submissions/{submission_id}/grade` | `submission_grade` | Role/auth dependency |
| attendance.py | 42 | POST | `/api/attendance/mark` | `mark_attendance` | Role/auth dependency |
| attendance.py | 138 | GET | `/api/attendance/slot/{slot_id}` | `slot_attendance` | Role/auth dependency |
| attendance.py | 158 | GET | `/api/attendance/slot/{slot_id}/date/{date_str}` | `slot_date_attendance` | Role/auth dependency |
| attendance.py | 179 | GET | `/api/attendance/my` | `my_attendance` | Role/auth dependency |
| attendance.py | 196 | GET | `/api/attendance/my-summary` | `my_summary` | Role/auth dependency |
| attendance.py | 241 | GET | `/api/attendance/summary/{course_id}` | `course_summary` | Role/auth dependency |
| attendance.py | 294 | GET | `/api/attendance/student/{student_id}/course/{course_id}` | `student_detail` | Role/auth dependency |
| auth.py | 45 | POST | `/api/auth-register` | `register` | Public |
| auth.py | 82 | POST | `/api/auth-login` | `login` | Public |
| auth.py | 127 | POST | `/api/auth-sessions/revoke-all` | `revoke_all_sessions` | Role/auth dependency |
| auth.py | 138 | POST | `/api/auth-logout` | `logout` | Role/auth dependency |
| auth.py | 158 | GET | `/api/auth-me` | `me` | Role/auth dependency |
| auth.py | 172 | PATCH | `/api/auth-me/language` | `update_language` | Role/auth dependency |
| auth.py | 225 | POST | `/api/auth-password/change` | `change_password` | Role/auth dependency |
| auth.py | 245 | POST | `/api/auth-password/reset-request` | `request_password_reset` | Public |
| auth.py | 276 | POST | `/api/auth-password/reset` | `confirm_password_reset` | Public |
| auth.py | 303 | POST | `/api/auth-mfa/enroll` | `mfa_enroll` | Role/auth dependency |
| auth.py | 324 | POST | `/api/auth-mfa/verify` | `mfa_verify` | Role/auth dependency |
| auth.py | 344 | POST | `/api/auth-mfa/login` | `mfa_login_verify` | Public |
| auth.py | 383 | POST | `/api/auth-mfa/recover` | `mfa_recover` | Role/auth dependency |
| certificates.py | 104 | POST | `/api/certificates/claim/{course_id}` | `claim_certificate` | Role/auth dependency |
| certificates.py | 124 | POST | `/api/certificates/admin/issue` | `admin_issue` | Role/auth dependency |
| certificates.py | 146 | GET | `/api/certificates/my` | `my_certificates` | Role/auth dependency |
| community.py | 62 | POST | `/api/discussions/threads` | `thread_create` | Role/auth dependency |
| community.py | 100 | GET | `/api/discussions/threads` | `thread_list` | Role/auth dependency |
| community.py | 137 | GET | `/api/discussions/threads/{thread_id}` | `thread_get` | Role/auth dependency |
| community.py | 161 | PATCH | `/api/discussions/threads/{thread_id}` | `thread_update` | Role/auth dependency |
| community.py | 194 | DELETE | `/api/discussions/threads/{thread_id}` | `thread_delete` | Role/auth dependency |
| community.py | 221 | POST | `/api/discussions/threads/{thread_id}/replies` | `reply_create` | Role/auth dependency |
| community.py | 263 | DELETE | `/api/discussions/replies/{reply_id}` | `reply_delete` | Role/auth dependency |
| community.py | 287 | POST | `/api/study-groups` | `group_create` | Role/auth dependency |
| community.py | 317 | GET | `/api/study-groups` | `group_list` | Role/auth dependency |
| community.py | 344 | POST | `/api/study-groups/{group_id}/join` | `group_join` | Role/auth dependency |
| community.py | 369 | POST | `/api/study-groups/{group_id}/leave` | `group_leave` | Role/auth dependency |
| community.py | 393 | DELETE | `/api/study-groups/{group_id}` | `group_delete` | Role/auth dependency |
| courses.py | 21 | GET | `/api/course-list` | `course_list` | Public |
| courses.py | 31 | POST | `/api/course-create` | `course_create` | Role/auth dependency |
| courses.py | 68 | PATCH | `/api/course-update` | `course_update` | Role/auth dependency |
| courses.py | 117 | DELETE | `/api/course-delete` | `course_delete` | Role/auth dependency |
| finance.py | 29 | GET | `/api/finance/invoices/my` | `my_invoices` | Role/auth dependency |
| finance.py | 40 | GET | `/api/finance/invoices/{invoice_id}` | `get_invoice` | Role/auth dependency |
| finance.py | 55 | GET | `/api/finance/invoices` | `admin_list_invoices` | Role/auth dependency |
| finance.py | 91 | GET | `/api/finance/summary` | `finance_summary` | Role/auth dependency |
| finance.py | 149 | POST | `/api/finance/invoices/{invoice_id}/refund` | `admin_refund` | Role/auth dependency |
| finance.py | 170 | GET | `/api/finance/invoices.csv` | `export_invoices_csv` | Role/auth dependency |
| gamification.py | 14 | GET | `/api/gamification/me` | `my_gamification` | Role/auth dependency |
| gamification.py | 48 | GET | `/api/gamification/leaderboard` | `leaderboard` | Public |
| guardian.py | 34 | POST | `/api/admin/guardians` | `admin_create_guardian` | Role/auth dependency |
| guardian.py | 100 | POST | `/api/admin/guardian-links` | `admin_link` | Role/auth dependency |
| guardian.py | 138 | GET | `/api/admin/guardian-links` | `admin_links` | Role/auth dependency |
| guardian.py | 159 | DELETE | `/api/admin/guardian-links/{link_id}` | `admin_unlink` | Role/auth dependency |
| guardian.py | 174 | GET | `/api/guardian/students` | `guardian_students` | Role/auth dependency |
| guardian.py | 211 | GET | `/api/guardian/students/{student_id}` | `guardian_student_detail` | Role/auth dependency |
| homepage.py | 71 | GET | `/api/homepage-content` | `homepage_public` | Public |
| homepage.py | 80 | GET | `/api/admin/homepage-content` | `homepage_admin_get` | Role/auth dependency |
| homepage.py | 86 | PATCH | `/api/admin/homepage-content` | `homepage_admin_patch` | Role/auth dependency |
| institutions.py | 69 | POST | `/api/institutions` | `create_institution` | Role/auth dependency |
| institutions.py | 102 | GET | `/api/institutions` | `list_institutions` | Role/auth dependency |
| institutions.py | 120 | PATCH | `/api/institutions/{institution_id}` | `update_institution` | Role/auth dependency |
| institutions.py | 167 | POST | `/api/institutions/memberships` | `create_membership` | Role/auth dependency |
| institutions.py | 191 | DELETE | `/api/institutions/memberships/{membership_id}` | `revoke_membership` | Role/auth dependency |
| jobs.py | 30 | POST | `/api/jobs` | `job_create` | Role/auth dependency |
| jobs.py | 68 | GET | `/api/jobs/public` | `job_public_list` | Public |
| jobs.py | 107 | GET | `/api/jobs/public/{job_id}` | `job_public_get` | Public |
| jobs.py | 116 | GET | `/api/jobs` | `job_admin_list` | Role/auth dependency |
| jobs.py | 132 | GET | `/api/jobs/{job_id}` | `job_admin_get` | Role/auth dependency |
| jobs.py | 144 | PATCH | `/api/jobs/{job_id}` | `job_update` | Role/auth dependency |
| jobs.py | 171 | DELETE | `/api/jobs/{job_id}` | `job_delete` | Role/auth dependency |
| learning.py | 58 | POST | `/api/session-create` | `session_create` | Role/auth dependency |
| learning.py | 87 | GET | `/api/session-list` | `session_list` | Role/auth dependency |
| learning.py | 121 | PATCH | `/api/session-update` | `session_update` | Role/auth dependency |
| learning.py | 152 | POST | `/api/session-progress` | `session_progress` | Role/auth dependency |
| learning.py | 200 | POST | `/api/quiz-submit` | `quiz_submit` | Role/auth dependency |
| learning.py | 295 | POST | `/api/submission-review` | `submission_review` | Role/auth dependency |
| live.py | 96 | POST | `/api/live/sessions` | `session_create` | Role/auth dependency |
| live.py | 150 | GET | `/api/live/sessions` | `session_list` | Role/auth dependency |
| live.py | 206 | GET | `/api/live/sessions/{session_id}` | `session_get` | Role/auth dependency |
| live.py | 221 | PATCH | `/api/live/sessions/{session_id}` | `session_update` | Role/auth dependency |
| live.py | 248 | POST | `/api/live/sessions/{session_id}/cancel` | `session_cancel` | Role/auth dependency |
| live.py | 272 | POST | `/api/live/sessions/{session_id}/join` | `session_join` | Role/auth dependency |
| live.py | 316 | POST | `/api/live/sessions/{session_id}/leave` | `session_leave` | Role/auth dependency |
| live.py | 350 | GET | `/api/live/sessions/{session_id}/attendance` | `session_attendance` | Role/auth dependency |
| media.py | 42 | POST | `/api/media` | `media_create` | Role/auth dependency |
| media.py | 74 | GET | `/api/media` | `media_list` | Role/auth dependency |
| media.py | 90 | DELETE | `/api/media/{media_id}` | `media_delete` | Role/auth dependency |
| modules.py | 38 | POST | `/api/modules` | `module_create` | Role/auth dependency |
| modules.py | 65 | GET | `/api/modules` | `module_list` | Public |
| modules.py | 93 | GET | `/api/modules/{module_id}` | `module_get` | Public |
| modules.py | 102 | DELETE | `/api/modules/{module_id}` | `module_delete` | Role/auth dependency |
| modules.py | 125 | PATCH | `/api/modules/{module_id}` | `module_update` | Role/auth dependency |
| modules.py | 208 | POST | `/api/modules/{module_id}/move-up` | `module_move_up` | Role/auth dependency |
| modules.py | 216 | POST | `/api/modules/{module_id}/move-down` | `module_move_down` | Role/auth dependency |
| modules.py | 225 | GET | `/api/modules/course/{course_id}/curriculum` | `course_curriculum` | Public |
| notifications.py | 37 | GET | `/api/notifications` | `notifications_list` | Role/auth dependency |
| notifications.py | 55 | GET | `/api/notifications/unread-count` | `unread_count` | Role/auth dependency |
| notifications.py | 63 | PATCH | `/api/notifications/{notification_id}/read` | `mark_read` | Role/auth dependency |
| notifications.py | 81 | PATCH | `/api/notifications/read-all` | `mark_all_read` | Role/auth dependency |
| payments.py | 36 | POST | `/api/paystack-initialize` | `paystack_initialize` | Role/auth dependency |
| payments.py | 107 | POST | `/api/paystack-verify` | `paystack_verify` | Role/auth dependency |
| payments.py | 169 | POST | `/api/paystack-webhook` | `paystack_webhook` | Public |
| public.py | 8 | GET | `/api/public-stats` | `public_stats` | Public |
| public_api.py | 25 | GET | `/api/courses/search` | `courses_search` | Public |
| public_api.py | 70 | GET | `/api/instructors` | `instructors_list` | Public |
| public_api.py | 95 | GET | `/api/instructors/{instructor_id}` | `instructor_detail` | Public |
| public_api.py | 128 | GET | `/api/events/upcoming` | `events_upcoming` | Public |
| public_api.py | 165 | GET | `/api/certificates/verify/{certificate_id}` | `certificate_verify` | Public |
| quizzes.py | 56 | POST | `/api/quizzes` | `quiz_create` | Role/auth dependency |
| quizzes.py | 102 | GET | `/api/quizzes` | `quiz_list` | Role/auth dependency |
| quizzes.py | 137 | GET | `/api/quizzes/{quiz_id}` | `quiz_get` | Role/auth dependency |
| quizzes.py | 171 | POST | `/api/quizzes/{quiz_id}/start` | `quiz_start` | Role/auth dependency |
| quizzes.py | 227 | POST | `/api/quizzes/{quiz_id}/submit` | `quiz_submit` | Role/auth dependency |
| quizzes.py | 315 | GET | `/api/quizzes/{quiz_id}/attempts` | `quiz_attempts` | Role/auth dependency |
| quizzes.py | 335 | GET | `/api/quizzes/my-attempts` | `my_attempts` | Role/auth dependency |
| quizzes.py | 365 | PATCH | `/api/quizzes/attempts/{attempt_id}/grade` | `attempt_grade` | Role/auth dependency |
| reels.py | 31 | GET | `/api/reels/upload-signature` | `upload_signature` | Role/auth dependency |
| reels.py | 45 | POST | `/api/reels` | `reel_create` | Role/auth dependency |
| reels.py | 85 | GET | `/api/reels` | `reel_list` | Role/auth dependency |
| reels.py | 125 | POST | `/api/reels/{reel_id}/view` | `reel_view` | Public |
| reels.py | 136 | POST | `/api/reels/{reel_id}/like` | `reel_like` | Role/auth dependency |
| reels.py | 162 | GET | `/api/reels/{reel_id}/liked` | `reel_liked` | Role/auth dependency |
| reels.py | 173 | PATCH | `/api/reels/{reel_id}/approve` | `reel_approve` | Role/auth dependency |
| reels.py | 189 | PATCH | `/api/reels/{reel_id}/reject` | `reel_reject` | Role/auth dependency |
| reels.py | 206 | DELETE | `/api/reels/{reel_id}` | `reel_delete` | Role/auth dependency |
| resources.py | 55 | GET | `/api/resources/upload-signature` | `upload_signature` | Role/auth dependency |
| resources.py | 67 | POST | `/api/resources` | `resource_create` | Role/auth dependency |
| resources.py | 135 | GET | `/api/resources` | `resource_list` | Role/auth dependency |
| resources.py | 189 | POST | `/api/resources/{resource_id}/download` | `resource_download` | Role/auth dependency |
| resources.py | 220 | DELETE | `/api/resources/{resource_id}` | `resource_delete` | Role/auth dependency |
| resources.py | 239 | PATCH | `/api/resources/{resource_id}/approve` | `resource_approve` | Role/auth dependency |
| resources.py | 255 | PATCH | `/api/resources/{resource_id}/reject` | `resource_reject` | Role/auth dependency |
| search.py | 17 | GET | `/api/search` | `global_search` | Public |
| timetable.py | 98 | POST | `/api/timetable/slots` | `slot_create` | Role/auth dependency |
| timetable.py | 149 | GET | `/api/timetable/slots` | `slot_list` | Public |
| timetable.py | 182 | GET | `/api/timetable/slots/{slot_id}` | `slot_get` | Public |
| timetable.py | 191 | PATCH | `/api/timetable/slots/{slot_id}` | `slot_update` | Role/auth dependency |
| timetable.py | 242 | DELETE | `/api/timetable/slots/{slot_id}` | `slot_delete` | Role/auth dependency |
| timetable.py | 260 | GET | `/api/timetable/my-schedule` | `my_schedule` | Role/auth dependency |
| timetable.py | 286 | GET | `/api/timetable/my-teaching` | `my_teaching` | Role/auth dependency |
| uploads.py | 43 | POST | `/api/upload-material` | `upload_material` | Role/auth dependency |
| uploads.py | 87 | GET | `/api/upload-student-file` | `upload_student_file_signature` | Role/auth dependency |
| uploads.py | 124 | POST | `/api/upload-student-file` | `upload_student_file_record` | Role/auth dependency |
| welfare.py | 58 | POST | `/api/welfare/tickets` | `create_ticket` | Role/auth dependency |
| welfare.py | 108 | GET | `/api/welfare/tickets/my` | `my_tickets` | Role/auth dependency |
| welfare.py | 121 | GET | `/api/welfare/tickets/{ticket_id}` | `get_ticket` | Role/auth dependency |
| welfare.py | 141 | POST | `/api/welfare/tickets/{ticket_id}/reply` | `student_reply` | Role/auth dependency |
| welfare.py | 181 | GET | `/api/welfare/admin/tickets` | `admin_list` | Role/auth dependency |
| welfare.py | 219 | POST | `/api/welfare/admin/tickets/{ticket_id}/reply` | `admin_reply` | Role/auth dependency |
| welfare.py | 279 | PATCH | `/api/welfare/admin/tickets/{ticket_id}/status` | `admin_update_status` | Role/auth dependency |
| welfare.py | 332 | GET | `/api/welfare/admin/stats` | `admin_stats` | Role/auth dependency |
| work_items.py | 26 | POST | `/api/work/notes` | `create_note` | Role/auth dependency |
| work_items.py | 47 | GET | `/api/work/notes` | `list_notes` | Role/auth dependency |
| work_items.py | 63 | GET | `/api/work/notes/{note_id}` | `get_note` | Role/auth dependency |
| work_items.py | 76 | DELETE | `/api/work/notes/{note_id}` | `delete_note` | Role/auth dependency |
| work_items.py | 86 | POST | `/api/work/tasks` | `create_task` | Role/auth dependency |
| work_items.py | 106 | GET | `/api/work/tasks` | `list_tasks` | Role/auth dependency |
| work_items.py | 120 | PATCH | `/api/work/tasks/{task_id}` | `update_task` | Role/auth dependency |

## Summary

- Active backend: `apps/api/app/main.py`.
- Legacy `backend/app/` is absent and not part of the current runnable implementation.
- Public routes and auth classifications are source-derived; object-level and tenant coverage requires route-specific review.
- `require_role` and `get_current_user` are the authoritative local auth mechanisms until policy enforcement is connected.

## Phase 4.2.3 security matrix — reviewed subset

This table records only the route families actually traced in Phase 4.2.3. The route inventory above is complete as a method/path listing, but it is **not** a complete authorization matrix: other route families still need operation-by-operation verification.

| Method / path | Auth / role | Tenant and object boundary now checked | Collections / write targets | Test evidence |
|---|---|---|---|---|
| `POST /api/assignments` | Active session; staff/admin | Parent course must exist; institutional course requires active direct/ancestor membership; staff also requires course assignment | reads `courses`, `institutions`, `institution_memberships`, `staffassignments`; inserts `assignments` | New `test_staff_assignment_access_requires_course_institution_membership` |
| `GET /api/assignments[?courseId=…]` | Active session; student/staff/admin | Course-filtered reads require course membership; students require paid enrollment; staff require assignment. Unfiltered student/staff lists filter course IDs through those checks | reads `assignments`, `enrollments`, `staffassignments`, course/membership collections | Same new test covers cross-institution list denial |
| `GET /api/assignments/{assignment_id}` | Active session; student/staff/admin | Parent course membership plus student enrollment or staff assignment; student submission query remains scoped to current student | reads `assignments`, `courses`, memberships, enrollments, `submissions` | Existing assignment tests; new test checks cross-institution detail denial |
| `DELETE /api/assignments/{assignment_id}` | Active session; staff/admin | Parent course membership and staff assignment; submissions deleted by authorized assignment ID | deletes `assignments`, `submissions` | New test checks cross-institution delete denial |
| `POST /api/assignments/{assignment_id}/submit` | Active session; student | Parent course membership and paid enrollment; submission read/write includes assignment and current student IDs | reads `assignments`, courses/membership, enrollments, `submissions`; inserts/updates `submissions` | Existing submit/grade tests; test execution prohibited in this phase |
| `GET /api/assignments/{assignment_id}/submissions`, `PATCH /api/assignments/submissions/{submission_id}/grade` | Active session; staff/admin | Parent assignment resolves to course; membership and staff course assignment checked | reads `submissions`, `assignments`, `courses`; updates `submissions` | Existing assignment tests; no new runtime evidence |
| `POST /api/attendance/mark` | Active session; staff/admin | Slot resolves to course; staff membership/assignment checked; each student must have paid enrollment and active student membership before batch writes | reads `timetable_slots`, `enrollments`, `users`, memberships; upserts `attendance` | New two-institution test authored; not run |
| `GET /api/attendance/slot/{slot_id}`, `GET /api/attendance/slot/{slot_id}/date/{date_str}` | Active session; staff/admin | Slot resolves to course; institution membership and staff assignment checked before attendance query | reads `timetable_slots`, `attendance`, courses/membership, `staffassignments` | New two-institution test authored for slot read; not run |
| `GET /api/attendance/my`, `GET /api/attendance/my-summary` | Active session; student | Records limited to current student, paid enrollments and currently accessible course institutions | reads `attendance`, `enrollments`, `courses`, memberships | Existing attendance tests; test execution prohibited |
| `GET /api/attendance/summary/{course_id}`, `GET /api/attendance/student/{student_id}/course/{course_id}` | Active session; staff/admin | Course membership and staff assignment checked; student detail additionally requires paid enrollment and active student membership | reads `enrollments`, `users`, `attendance`, course/membership | Existing tests; no route-wide result claimed |
| `POST /api/paystack-initialize`, `POST /api/paystack-verify` | Active session; student | Uses authenticated student ID; course membership checked against persisted course. Verification binds provider reference, amount and NGN currency to stored payment | reads/writes `payments`, `courses`, `enrollments`; external Paystack calls untested | New validation is source-reviewed; no provider integration test run |
| `POST /api/paystack-webhook` | Unauthenticated; Paystack HMAC required | Signed metadata must exactly match stored pending payment owner/course; amount/currency must match; conditional pending-to-success update prevents repeat processing | reads/updates `payments`; upserts `enrollments`; reads `courses`; triggers notification/invoice | New mismatched-owner test authored; existing positive fixtures updated; not run |
| `POST /api/upload-material`, `GET/POST /api/upload-student-file` | Active session; staff/admin or student | Parent course membership checked; staff course assignment or student paid enrollment also required before signature/record operation | reads `courses`, `sessions`, `staffassignments`, `enrollments`, memberships; updates `progresses`; external Cloudinary signing | New two-institution upload/signature/record tests authored; not run |

### Explicitly unverified families

Guardian views use `guardian_links` relationship checks but this phase did not establish tenant membership/ownership on guardian creation, link administration, student detail, enrollments, payments or scores. Finance administration and exports, global analytics/exports, staff/student records, notifications, and public resource routes were not fully audited. No non-empty worker implementation was found in `apps/api/app/workers`; scheduled-job tenant propagation was not demonstrated.

Current course authorization loads the exact parent course and checks `institutionId` against active membership/ancestor IDs. Course-less legacy data still bypasses institution membership by design and remains a migration/classification gap. Policy decisions remain enforced only on the previously documented quiz/resource routes.
