# Phase 4.2.4 endpoint authorization declaration inventory

Runtime source: active FastAPI router registrations; 197 operations including `GET /health` (excluding docs/OpenAPI routes). Source paths in the table are relative to `apps/api/`. This inventory extracts declared authentication dependencies, not proof of tenant/object query scoping.

| Method | Path | Handler | Declared auth policy | Source |
|---|---|---|---|---|
| `GET` | `/health` | `health` | Public (no auth dependency; verify handler policy) | `app/main.py:81` |
| `POST` | `/api/academic/semesters` | `semester_create` | require_role(admin) | `app/routers/academic.py:45` |
| `GET` | `/api/academic/semesters` | `semester_list` | Public (no auth dependency; verify handler policy) | `app/routers/academic.py:74` |
| `GET` | `/api/academic/semesters/current` | `semester_current` | Public (no auth dependency; verify handler policy) | `app/routers/academic.py:90` |
| `GET` | `/api/academic/semesters/{semester_id}` | `semester_get` | Public (no auth dependency; verify handler policy) | `app/routers/academic.py:119` |
| `PATCH` | `/api/academic/semesters/{semester_id}` | `semester_update` | require_role(admin) | `app/routers/academic.py:127` |
| `POST` | `/api/academic/semesters/{semester_id}/activate` | `semester_activate` | require_role(admin) | `app/routers/academic.py:160` |
| `POST` | `/api/academic/semesters/{semester_id}/archive` | `semester_archive` | require_role(admin) | `app/routers/academic.py:186` |
| `DELETE` | `/api/academic/semesters/{semester_id}` | `semester_delete` | require_role(admin) | `app/routers/academic.py:205` |
| `POST` | `/api/academic/calendar/events` | `event_create` | require_role(admin) | `app/routers/academic.py:228` |
| `GET` | `/api/academic/calendar/events` | `event_list` | Optional authenticated session; handler must enforce visibility/ownership | `app/routers/academic.py:266` |
| `GET` | `/api/academic/calendar/events/{event_id}` | `event_get` | Public (no auth dependency; verify handler policy) | `app/routers/academic.py:294` |
| `PATCH` | `/api/academic/calendar/events/{event_id}` | `event_update` | require_role(admin) | `app/routers/academic.py:302` |
| `DELETE` | `/api/academic/calendar/events/{event_id}` | `event_delete` | require_role(admin) | `app/routers/academic.py:339` |
| `GET` | `/api/admin-users` | `admin_users` | require_role(admin) | `app/routers/admin.py:30` |
| `PATCH` | `/api/admin-user-update` | `admin_user_update` | require_role(admin) | `app/routers/admin.py:49` |
| `DELETE` | `/api/admin-user-delete` | `admin_user_delete` | require_role(admin) | `app/routers/admin.py:84` |
| `POST` | `/api/admin-assign-staff` | `admin_assign_staff` | require_role(admin) | `app/routers/admin.py:108` |
| `GET` | `/api/admin-logs` | `admin_logs` | require_role(admin) | `app/routers/admin.py:153` |
| `PATCH` | `/api/admin-marks-edit` | `admin_marks_edit` | require_role(admin) | `app/routers/admin.py:172` |
| `POST` | `/api/admin-verify-payment` | `admin_verify_payment` | require_role(admin) | `app/routers/admin.py:198` |
| `POST` | `/api/admissions/apply` | `apply` | Public (no auth dependency; verify handler policy) | `app/routers/admissions.py:32` |
| `GET` | `/api/admissions/check` | `check_status` | Public (no auth dependency; verify handler policy) | `app/routers/admissions.py:68` |
| `GET` | `/api/admissions` | `list_applications` | require_role(admin) | `app/routers/admissions.py:86` |
| `GET` | `/api/admissions/{application_id}` | `get_application` | require_role(admin) | `app/routers/admissions.py:107` |
| `PATCH` | `/api/admissions/{application_id}/approve` | `approve` | require_role(admin) | `app/routers/admissions.py:119` |
| `PATCH` | `/api/admissions/{application_id}/reject` | `reject` | require_role(admin) | `app/routers/admissions.py:186` |
| `GET` | `/api/analytics/overview` | `overview` | require_role(admin) | `app/routers/analytics.py:36` |
| `GET` | `/api/analytics/courses` | `course_breakdown` | require_role(admin) | `app/routers/analytics.py:108` |
| `GET` | `/api/analytics/recent` | `recent_activity` | require_role(admin) | `app/routers/analytics.py:143` |
| `GET` | `/api/analytics/student` | `student_analytics` | require_role(student) | `app/routers/analytics.py:168` |
| `GET` | `/api/analytics/staff` | `staff_analytics` | require_role(staff) | `app/routers/analytics.py:298` |
| `GET` | `/api/analytics/export/{kind}` | `export_csv` | require_role(admin) | `app/routers/analytics.py:411` |
| `POST` | `/api/assignments` | `assignment_create` | require_role(staff,admin) | `app/routers/assignments.py:56` |
| `GET` | `/api/assignments` | `assignment_list` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/assignments.py:104` |
| `GET` | `/api/assignments/{assignment_id}` | `assignment_detail` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/assignments.py:168` |
| `DELETE` | `/api/assignments/{assignment_id}` | `assignment_delete` | require_role(staff,admin) | `app/routers/assignments.py:203` |
| `POST` | `/api/assignments/{assignment_id}/submit` | `assignment_submit` | require_role(student) | `app/routers/assignments.py:223` |
| `GET` | `/api/assignments/{assignment_id}/submissions` | `assignment_submissions` | require_role(staff,admin) | `app/routers/assignments.py:279` |
| `PATCH` | `/api/assignments/submissions/{submission_id}/grade` | `submission_grade` | require_role(staff,admin) | `app/routers/assignments.py:300` |
| `POST` | `/api/attendance/mark` | `mark_attendance` | require_role(staff,admin) | `app/routers/attendance.py:42` |
| `GET` | `/api/attendance/slot/{slot_id}` | `slot_attendance` | require_role(staff,admin) | `app/routers/attendance.py:153` |
| `GET` | `/api/attendance/slot/{slot_id}/date/{date_str}` | `slot_date_attendance` | require_role(staff,admin) | `app/routers/attendance.py:178` |
| `GET` | `/api/attendance/my` | `my_attendance` | require_role(student) | `app/routers/attendance.py:204` |
| `GET` | `/api/attendance/my-summary` | `my_summary` | require_role(student) | `app/routers/attendance.py:244` |
| `GET` | `/api/attendance/summary/{course_id}` | `course_summary` | require_role(staff,admin) | `app/routers/attendance.py:295` |
| `GET` | `/api/attendance/student/{student_id}/course/{course_id}` | `student_detail` | require_role(staff,admin) | `app/routers/attendance.py:353` |
| `POST` | `/api/auth-register` | `register` | Public (no auth dependency; verify handler policy) | `app/routers/auth.py:44` |
| `POST` | `/api/auth-login` | `login` | Public (no auth dependency; verify handler policy) | `app/routers/auth.py:81` |
| `POST` | `/api/auth-sessions/revoke-all` | `revoke_all_sessions` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/auth.py:126` |
| `POST` | `/api/auth-logout` | `logout` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/auth.py:137` |
| `GET` | `/api/auth-me` | `me` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/auth.py:157` |
| `PATCH` | `/api/auth-me/language` | `update_language` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/auth.py:171` |
| `POST` | `/api/auth-password/change` | `change_password` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/auth.py:224` |
| `POST` | `/api/auth-password/reset-request` | `request_password_reset` | Public (no auth dependency; verify handler policy) | `app/routers/auth.py:244` |
| `POST` | `/api/auth-password/reset` | `confirm_password_reset` | Public (no auth dependency; verify handler policy) | `app/routers/auth.py:275` |
| `POST` | `/api/auth-mfa/enroll` | `mfa_enroll` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/auth.py:302` |
| `POST` | `/api/auth-mfa/verify` | `mfa_verify` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/auth.py:323` |
| `POST` | `/api/auth-mfa/login` | `mfa_login_verify` | Public (no auth dependency; verify handler policy) | `app/routers/auth.py:343` |
| `POST` | `/api/auth-mfa/recover-login` | `mfa_pending_recover` | Public (no auth dependency; verify handler policy) | `app/routers/auth.py:383` |
| `POST` | `/api/auth-mfa/recover` | `mfa_recover` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/auth.py:438` |
| `POST` | `/api/certificates/claim/{course_id}` | `claim_certificate` | require_role(student) | `app/routers/certificates.py:103` |
| `POST` | `/api/certificates/admin/issue` | `admin_issue` | require_role(admin) | `app/routers/certificates.py:123` |
| `GET` | `/api/certificates/my` | `my_certificates` | require_role(student) | `app/routers/certificates.py:145` |
| `POST` | `/api/discussions/threads` | `thread_create` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/community.py:60` |
| `GET` | `/api/discussions/threads` | `thread_list` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/community.py:99` |
| `GET` | `/api/discussions/threads/{thread_id}` | `thread_get` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/community.py:136` |
| `PATCH` | `/api/discussions/threads/{thread_id}` | `thread_update` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/community.py:160` |
| `DELETE` | `/api/discussions/threads/{thread_id}` | `thread_delete` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/community.py:193` |
| `POST` | `/api/discussions/threads/{thread_id}/replies` | `reply_create` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/community.py:215` |
| `DELETE` | `/api/discussions/replies/{reply_id}` | `reply_delete` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/community.py:262` |
| `POST` | `/api/study-groups` | `group_create` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/community.py:285` |
| `GET` | `/api/study-groups` | `group_list` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/community.py:316` |
| `POST` | `/api/study-groups/{group_id}/join` | `group_join` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/community.py:343` |
| `POST` | `/api/study-groups/{group_id}/leave` | `group_leave` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/community.py:368` |
| `DELETE` | `/api/study-groups/{group_id}` | `group_delete` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/community.py:392` |
| `GET` | `/api/course-list` | `course_list` | Public (no auth dependency; verify handler policy) | `app/routers/courses.py:20` |
| `POST` | `/api/course-create` | `course_create` | require_role(admin) | `app/routers/courses.py:30` |
| `PATCH` | `/api/course-update` | `course_update` | require_role(admin) | `app/routers/courses.py:67` |
| `DELETE` | `/api/course-delete` | `course_delete` | require_role(admin) | `app/routers/courses.py:116` |
| `GET` | `/api/finance/invoices/my` | `my_invoices` | require_role(student) | `app/routers/finance.py:29` |
| `GET` | `/api/finance/invoices/{invoice_id}` | `get_invoice` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/finance.py:47` |
| `GET` | `/api/finance/invoices` | `admin_list_invoices` | require_role(admin) | `app/routers/finance.py:64` |
| `GET` | `/api/finance/summary` | `finance_summary` | require_role(admin) | `app/routers/finance.py:100` |
| `POST` | `/api/finance/invoices/{invoice_id}/refund` | `admin_refund` | require_role(admin) | `app/routers/finance.py:158` |
| `GET` | `/api/finance/invoices.csv` | `export_invoices_csv` | require_role(admin) | `app/routers/finance.py:179` |
| `GET` | `/api/gamification/me` | `my_gamification` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/gamification.py:13` |
| `GET` | `/api/gamification/leaderboard` | `leaderboard` | Public (no auth dependency; verify handler policy) | `app/routers/gamification.py:47` |
| `POST` | `/api/admin/guardians` | `admin_create_guardian` | require_role(admin) | `app/routers/guardian.py:141` |
| `POST` | `/api/admin/guardian-links` | `admin_link` | require_role(admin) | `app/routers/guardian.py:213` |
| `GET` | `/api/admin/guardian-links` | `admin_links` | require_role(admin) | `app/routers/guardian.py:258` |
| `DELETE` | `/api/admin/guardian-links/{link_id}` | `admin_unlink` | require_role(admin) | `app/routers/guardian.py:279` |
| `GET` | `/api/guardian/students` | `guardian_students` | require_role(guardian) | `app/routers/guardian.py:294` |
| `GET` | `/api/guardian/students/{student_id}` | `guardian_student_detail` | require_role(guardian) | `app/routers/guardian.py:370` |
| `GET` | `/api/homepage-content` | `homepage_public` | Public (no auth dependency; verify handler policy) | `app/routers/homepage.py:70` |
| `GET` | `/api/admin/homepage-content` | `homepage_admin_get` | require_role(admin) | `app/routers/homepage.py:79` |
| `PATCH` | `/api/admin/homepage-content` | `homepage_admin_patch` | require_role(admin) | `app/routers/homepage.py:85` |
| `POST` | `/api/institutions` | `create_institution` | require_role(admin) | `app/routers/institutions.py:68` |
| `GET` | `/api/institutions` | `list_institutions` | require_role(admin,staff,student,guardian) | `app/routers/institutions.py:101` |
| `PATCH` | `/api/institutions/{institution_id}` | `update_institution` | require_role(admin) | `app/routers/institutions.py:119` |
| `POST` | `/api/institutions/memberships` | `create_membership` | require_role(admin) | `app/routers/institutions.py:166` |
| `DELETE` | `/api/institutions/memberships/{membership_id}` | `revoke_membership` | require_role(admin) | `app/routers/institutions.py:190` |
| `POST` | `/api/jobs` | `job_create` | require_role(admin) | `app/routers/jobs.py:29` |
| `GET` | `/api/jobs/public` | `job_public_list` | Public (no auth dependency; verify handler policy) | `app/routers/jobs.py:67` |
| `GET` | `/api/jobs/public/{job_id}` | `job_public_get` | Public (no auth dependency; verify handler policy) | `app/routers/jobs.py:106` |
| `GET` | `/api/jobs` | `job_admin_list` | require_role(admin) | `app/routers/jobs.py:115` |
| `GET` | `/api/jobs/{job_id}` | `job_admin_get` | require_role(admin) | `app/routers/jobs.py:131` |
| `PATCH` | `/api/jobs/{job_id}` | `job_update` | require_role(admin) | `app/routers/jobs.py:143` |
| `DELETE` | `/api/jobs/{job_id}` | `job_delete` | require_role(admin) | `app/routers/jobs.py:170` |
| `POST` | `/api/session-create` | `session_create` | require_role(staff,admin) | `app/routers/learning.py:62` |
| `GET` | `/api/session-list` | `session_list` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/learning.py:91` |
| `PATCH` | `/api/session-update` | `session_update` | require_role(staff,admin) | `app/routers/learning.py:125` |
| `POST` | `/api/session-progress` | `session_progress` | require_role(student) | `app/routers/learning.py:156` |
| `POST` | `/api/quiz-submit` | `quiz_submit` | require_role(student) | `app/routers/learning.py:205` |
| `POST` | `/api/submission-review` | `submission_review` | require_role(staff,admin) | `app/routers/learning.py:307` |
| `POST` | `/api/live/sessions` | `session_create` | require_role(staff,admin); write_rate_guard | `app/routers/live.py:95` |
| `GET` | `/api/live/sessions` | `session_list` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/live.py:149` |
| `GET` | `/api/live/sessions/{session_id}` | `session_get` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/live.py:211` |
| `PATCH` | `/api/live/sessions/{session_id}` | `session_update` | require_role(staff,admin) | `app/routers/live.py:226` |
| `POST` | `/api/live/sessions/{session_id}/cancel` | `session_cancel` | require_role(staff,admin) | `app/routers/live.py:253` |
| `POST` | `/api/live/sessions/{session_id}/join` | `session_join` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/live.py:277` |
| `POST` | `/api/live/sessions/{session_id}/leave` | `session_leave` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/live.py:321` |
| `GET` | `/api/live/sessions/{session_id}/attendance` | `session_attendance` | require_role(staff,admin) | `app/routers/live.py:352` |
| `POST` | `/api/media` | `media_create` | require_role(staff,admin) | `app/routers/media.py:41` |
| `GET` | `/api/media` | `media_list` | require_role(staff,admin) | `app/routers/media.py:73` |
| `DELETE` | `/api/media/{media_id}` | `media_delete` | require_role(admin) | `app/routers/media.py:89` |
| `POST` | `/api/modules` | `module_create` | require_role(staff,admin) | `app/routers/modules.py:37` |
| `GET` | `/api/modules` | `module_list` | Public (no auth dependency; verify handler policy) | `app/routers/modules.py:64` |
| `GET` | `/api/modules/{module_id}` | `module_get` | Public (no auth dependency; verify handler policy) | `app/routers/modules.py:92` |
| `DELETE` | `/api/modules/{module_id}` | `module_delete` | require_role(staff,admin) | `app/routers/modules.py:101` |
| `PATCH` | `/api/modules/{module_id}` | `module_update` | require_role(staff,admin) | `app/routers/modules.py:124` |
| `POST` | `/api/modules/{module_id}/move-up` | `module_move_up` | require_role(staff,admin) | `app/routers/modules.py:207` |
| `POST` | `/api/modules/{module_id}/move-down` | `module_move_down` | require_role(staff,admin) | `app/routers/modules.py:215` |
| `GET` | `/api/modules/course/{course_id}/curriculum` | `course_curriculum` | Public (no auth dependency; verify handler policy) | `app/routers/modules.py:224` |
| `GET` | `/api/notifications` | `notifications_list` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/notifications.py:36` |
| `GET` | `/api/notifications/unread-count` | `unread_count` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/notifications.py:54` |
| `PATCH` | `/api/notifications/{notification_id}/read` | `mark_read` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/notifications.py:62` |
| `PATCH` | `/api/notifications/read-all` | `mark_all_read` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/notifications.py:80` |
| `POST` | `/api/paystack-initialize` | `paystack_initialize` | require_role(student) | `app/routers/payments.py:36` |
| `POST` | `/api/paystack-verify` | `paystack_verify` | require_role(student) | `app/routers/payments.py:108` |
| `POST` | `/api/paystack-webhook` | `paystack_webhook` | Public (no auth dependency; verify handler policy) | `app/routers/payments.py:182` |
| `GET` | `/api/public-stats` | `public_stats` | Public (no auth dependency; verify handler policy) | `app/routers/public.py:7` |
| `GET` | `/api/courses/search` | `courses_search` | Public (no auth dependency; verify handler policy) | `app/routers/public_api.py:24` |
| `GET` | `/api/instructors` | `instructors_list` | Public (no auth dependency; verify handler policy) | `app/routers/public_api.py:69` |
| `GET` | `/api/instructors/{instructor_id}` | `instructor_detail` | Public (no auth dependency; verify handler policy) | `app/routers/public_api.py:94` |
| `GET` | `/api/events/upcoming` | `events_upcoming` | Public (no auth dependency; verify handler policy) | `app/routers/public_api.py:127` |
| `GET` | `/api/certificates/verify/{certificate_id}` | `certificate_verify` | Public (no auth dependency; verify handler policy) | `app/routers/public_api.py:164` |
| `POST` | `/api/quizzes` | `quiz_create` | require_role(staff,admin) | `app/routers/quizzes.py:57` |
| `GET` | `/api/quizzes` | `quiz_list` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/quizzes.py:103` |
| `GET` | `/api/quizzes/{quiz_id}` | `quiz_get` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/quizzes.py:148` |
| `POST` | `/api/quizzes/{quiz_id}/start` | `quiz_start` | require_role(student) | `app/routers/quizzes.py:189` |
| `POST` | `/api/quizzes/{quiz_id}/submit` | `quiz_submit` | require_role(student) | `app/routers/quizzes.py:246` |
| `GET` | `/api/quizzes/{quiz_id}/attempts` | `quiz_attempts` | require_role(staff,admin) | `app/routers/quizzes.py:334` |
| `GET` | `/api/quizzes/my-attempts` | `my_attempts` | require_role(student) | `app/routers/quizzes.py:354` |
| `PATCH` | `/api/quizzes/attempts/{attempt_id}/grade` | `attempt_grade` | require_role(staff,admin) | `app/routers/quizzes.py:384` |
| `GET` | `/api/reels/upload-signature` | `upload_signature` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/reels.py:30` |
| `POST` | `/api/reels` | `reel_create` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/reels.py:44` |
| `GET` | `/api/reels` | `reel_list` | Optional authenticated session; handler must enforce visibility/ownership | `app/routers/reels.py:84` |
| `POST` | `/api/reels/{reel_id}/view` | `reel_view` | Public (no auth dependency; verify handler policy) | `app/routers/reels.py:124` |
| `POST` | `/api/reels/{reel_id}/like` | `reel_like` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/reels.py:135` |
| `GET` | `/api/reels/{reel_id}/liked` | `reel_liked` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/reels.py:161` |
| `PATCH` | `/api/reels/{reel_id}/approve` | `reel_approve` | require_role(admin) | `app/routers/reels.py:172` |
| `PATCH` | `/api/reels/{reel_id}/reject` | `reel_reject` | require_role(admin) | `app/routers/reels.py:188` |
| `DELETE` | `/api/reels/{reel_id}` | `reel_delete` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/reels.py:205` |
| `GET` | `/api/resources/upload-signature` | `upload_signature` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/resources.py:55` |
| `POST` | `/api/resources` | `resource_create` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/resources.py:67` |
| `GET` | `/api/resources` | `resource_list` | Optional authenticated session; handler must enforce visibility/ownership | `app/routers/resources.py:148` |
| `POST` | `/api/resources/{resource_id}/download` | `resource_download` | Optional authenticated session; handler must enforce visibility/ownership | `app/routers/resources.py:216` |
| `DELETE` | `/api/resources/{resource_id}` | `resource_delete` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/resources.py:268` |
| `PATCH` | `/api/resources/{resource_id}/approve` | `resource_approve` | require_role(admin) | `app/routers/resources.py:295` |
| `PATCH` | `/api/resources/{resource_id}/reject` | `resource_reject` | require_role(admin) | `app/routers/resources.py:311` |
| `GET` | `/api/search` | `global_search` | Public (no auth dependency; verify handler policy) | `app/routers/search.py:16` |
| `POST` | `/api/timetable/slots` | `slot_create` | require_role(staff,admin) | `app/routers/timetable.py:97` |
| `GET` | `/api/timetable/slots` | `slot_list` | Public (no auth dependency; verify handler policy) | `app/routers/timetable.py:148` |
| `GET` | `/api/timetable/slots/{slot_id}` | `slot_get` | Public (no auth dependency; verify handler policy) | `app/routers/timetable.py:181` |
| `PATCH` | `/api/timetable/slots/{slot_id}` | `slot_update` | require_role(staff,admin) | `app/routers/timetable.py:190` |
| `DELETE` | `/api/timetable/slots/{slot_id}` | `slot_delete` | require_role(staff,admin) | `app/routers/timetable.py:241` |
| `GET` | `/api/timetable/my-schedule` | `my_schedule` | require_role(student) | `app/routers/timetable.py:259` |
| `GET` | `/api/timetable/my-teaching` | `my_teaching` | require_role(staff) | `app/routers/timetable.py:285` |
| `POST` | `/api/upload-material` | `upload_material` | require_role(staff,admin) | `app/routers/uploads.py:43` |
| `GET` | `/api/upload-student-file` | `upload_student_file_signature` | require_role(student) | `app/routers/uploads.py:85` |
| `POST` | `/api/upload-student-file` | `upload_student_file_record` | require_role(student) | `app/routers/uploads.py:123` |
| `POST` | `/api/welfare/tickets` | `create_ticket` | require_role(student) | `app/routers/welfare.py:83` |
| `GET` | `/api/welfare/tickets/my` | `my_tickets` | require_role(student) | `app/routers/welfare.py:133` |
| `GET` | `/api/welfare/tickets/{ticket_id}` | `get_ticket` | require_role(student,staff,admin) | `app/routers/welfare.py:146` |
| `POST` | `/api/welfare/tickets/{ticket_id}/reply` | `student_reply` | require_role(student) | `app/routers/welfare.py:166` |
| `GET` | `/api/welfare/admin/tickets` | `admin_list` | require_role(admin,staff) | `app/routers/welfare.py:206` |
| `POST` | `/api/welfare/admin/tickets/{ticket_id}/reply` | `admin_reply` | require_role(admin,staff) | `app/routers/welfare.py:245` |
| `PATCH` | `/api/welfare/admin/tickets/{ticket_id}/status` | `admin_update_status` | require_role(admin,staff) | `app/routers/welfare.py:305` |
| `GET` | `/api/welfare/admin/stats` | `admin_stats` | require_role(admin,staff) | `app/routers/welfare.py:358` |
| `POST` | `/api/work/notes` | `create_note` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/work_items.py:25` |
| `GET` | `/api/work/notes` | `list_notes` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/work_items.py:46` |
| `GET` | `/api/work/notes/{note_id}` | `get_note` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/work_items.py:62` |
| `DELETE` | `/api/work/notes/{note_id}` | `delete_note` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/work_items.py:75` |
| `POST` | `/api/work/tasks` | `create_task` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/work_items.py:85` |
| `GET` | `/api/work/tasks` | `list_tasks` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/work_items.py:105` |
| `PATCH` | `/api/work/tasks/{task_id}` | `update_task` | Authenticated session; handler must enforce role/object/tenant scope | `app/routers/work_items.py:119` |
