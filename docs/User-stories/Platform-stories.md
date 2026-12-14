# Platform stories

User stories for accounts, security, operations and the later extensions. Format and actors: [[User stories]].

[TOC]

## Accounts

### US-01 Sign in

As a **member**, I want to sign in personally on my phone or computer, so that the application knows who I am and what I may do.

- I sign in with my own account; there are no shared accounts.
- I stay signed in on my phone for a reasonable time, so that recording attendance does not start with a login.
- I can sign out, and I can regain access myself when I have lost it.
- Without a valid session nothing but the login is reachable.

Source: section 8 · Milestone: M2 · **Open:** login method, how accounts are created ([[SKS-7]])

### US-02 Manage people and roles

As an **administrator**, I want to create people, edit them and give them roles, so that everyone has the access their function needs.

- A person has a name, a membership status and any combination of roles.
- A role change takes effect at once, without the person signing in again.
- Role changes are logged.

Source: section 3, section 6 · Milestone: M2

### US-03 Handle a member who leaves

As an **administrator**, I want to deactivate a person who has left, so that they lose access while the club's records stay correct.

- A deactivated person can no longer sign in and no longer appears in the list for recording attendance.
- Their past visits and trainings led stay in the reports under their name.
- Their articles stay, with their name.

Source: TR-04 · Milestone: M2 · **Open:** what must be deleted and when ([[SKS-11]])

### US-04 See what is stored about me

As a **member**, I want to get the data stored about me and have it deleted when I leave, so that my rights are respected.

- On request, the administration can produce everything stored about one person.
- Deletion follows the club's retention rules and leaves the statistics consistent.

Source: section 8 (data protection); found through stressors ([[Architecture/Residuality-analysis]]) · Milestone: M2 for the mechanism · **Open:** ([[SKS-11]])

### US-05 Maintain the settings

As an **administrator**, I want to change system settings such as upload limits in the application, so that policy changes need no deployment.

Source: section 3 · Milestone: M2

## Security

### US-50 Keep the wrong people out (core C8)

As **the club**, I want every protected action refused for people without the permission, however they try, so that data cannot be changed or read by going around the screens.

- Calling a protected address or API endpoint directly, without the permission, is refused and changes nothing.
- This holds for every endpoint; a new endpoint without a declared permission fails the build.
- Refused attempts on changing actions are recorded.

Source: section 6 · Scenario: AC-8 · Milestone: M2

## Operations

### US-51 Install and update

As an **operator**, I want to bring the application up with one command on a host that runs Docker, and update it the same way, so that running it needs little time and no special knowledge.

- A documented environment file and `docker compose up -d` give a running application over HTTPS.
- An update is pulling new images and starting again; the data survives and migrations run by themselves.

Source: project goal ([[Architecture/Deployment]]) · Milestone: M2, tried in M0

### US-52 Recover from a loss

As an **operator**, I want to restore the application on a new host from a backup, so that a broken server does not cost the club its records.

- Backups run by themselves, are stored away from the server, and a failed backup is noticed.
- The restore procedure is written down and has been carried out once.

Source: section 8 · Milestone: M2

### US-53 Hand over operation

As **the club**, I want another person to be able to take over the server, so that the application does not depend on one volunteer.

- Domain, hosting and mail accounts belong to the club, not to a person.
- A runbook covers access, update, backup and restore.
- A new administrator can be created without the old one.

Source: found through stressors ([[Architecture/Residuality-analysis]]) · Milestone: M2 · **Open:** ([[SKS-7]])

## Later extensions

Short stories for the extensions of the specification ([[Extension backlog]]). They are refined when an extension is picked. Milestone: M3.

| ID | Story | Source |
| --- | --- | --- |
| US-60 | As an **administrator**, I want members and their status to come from ClubDesk, so that I do not maintain them twice. | BL-01 |
| US-61 | As a **training leader**, I want my sessions in my own calendar, updated when they move and removed when I am replaced, so that I do not have to check the application. | BL-02 |
| US-62 | As a **committee member**, I want reminders to go out for sessions without a leader and for held sessions without an attendance list, so that I do not have to chase people. | BL-03 |
| US-63 | As a **training leader**, I want to hand a session to a colleague who confirms it, so that a swap is arranged and recorded in one place. | BL-04 |
| US-64 | As a **committee member**, I want to export the statistics and see averages and comparisons, so that I can report to the board. | BL-05 |
| US-65 | As **the board**, I want selected approved articles on the club's homepage after a separate approval, so that the club shows its knowledge in public. | BL-08 |
