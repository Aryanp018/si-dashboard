# SI Dashboard – MVP Specification

## Purpose
Internal web application for SI Leaders and Mentors to manage
sessions, planning forms, materials, verification, and attendance
in one centralized system.

This is a side project, locally hosted during development.
If adopted, ownership moves to the university.

---

## Roles

### SI Leader
- Views assigned session schedule
- Completes planning forms ~24 hours before sessions
- Uploads session materials
- Handles content verification via email and uploads proof
- Records attendance after sessions

### Mentor
- Views assigned SI Leaders
- Reviews submitted planning forms
- Approves or requests revisions
- Leaves feedback/comments

---

## Core Workflow (Authoritative)

1. Session schedule already exists
2. SI Leader logs in
3. Leader opens a session
4. Leader completes planning form (draft → submit)
5. Leader uploads materials
6. Leader emails professor for content verification
7. Leader uploads screenshot proof of approval
8. Mentor reviews plan and verification
9. Next day, session is conducted
10. Leader records attendance

---

## Entities (Data Models)

### Session
- id
- title
- type (session / walk-in / training)
- start_time
- end_time
- location
- leader_id
- mentor_id

### PlanningForm
- id
- session_id
- goals_from_observation
- collaborated_with
- resources_used
- study_skill
- status (draft / submitted / approved / needs_revision)
- submitted_at

### PlanningBlock
- id
- planning_form_id
- block_type (icebreaker / warmup / main / closing)
- start_time
- end_time
- objective
- supplies_links
- activity_description

### Material
- id
- filename
- file_path
- uploaded_by
- session_id
- tags

### Verification
- id
- session_id
- status (not_requested / pending / approved / needs_changes)
- proof_file_path
- notes

### MentorFeedback
- id
- session_id
- mentor_id
- comment
- status_change
- created_at

### Attendance
- id
- session_id
- attendance_count
- notes
- recorded_at

---

## Status Rules

### Planning Form
- Draft → Submitted → Approved OR Needs Revision

### Verification
- Not Requested → Pending → Approved OR Needs Changes
- Approval requires uploaded proof screenshot

### Attendance
- Not Recorded → Recorded
- Can only be recorded after session start time

---

## Screens (MVP)

1. Login
2. Leader Dashboard
3. Calendar
4. Session Detail
   - Planning Form
   - Materials
   - Verification
   - Attendance
   - Mentor Feedback
5. Mentor Dashboard

---

## Out of Scope (For Now)
- Student PII
- Automated email sending
- QR attendance
- Inventory/supply tracking
- Admin panel
