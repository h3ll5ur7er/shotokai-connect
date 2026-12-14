# Cynefin assessment

Each service of [[Architecture/Services]] is placed in a Cynefin domain. The assessment was made on iteration 2 and extended for the split of iteration 3. The domain says how well the problem behind the service is understood, and therefore how to proceed. Its main use here is to find **missing constraints**: decisions or facts without which a service cannot be built with confidence ([[Process and milestones]], [[SKS-49]]).

[TOC]

## The domains and what they mean here

| Domain | The problem is | How to proceed | For a service this means |
| --- | --- | --- | --- |
| **Clear** | Known; cause and effect are obvious | Sense, categorize, respond; best practice | Build it the standard way. Do not design. |
| **Complicated** | Knowable by analysis or expertise | Sense, analyse, respond; good practice | Analyse, pick a proven approach, then build. |
| **Complex** | Only understood in hindsight; depends on how people behave | Probe, sense, respond; practice emerges | Run a small, safe experiment before committing: a spike or the clickable mock. |
| **Chaotic** | Without discernible order | Act, sense, respond | Not expected at design time. It is where a Clear service falls when its constraint was taken for granted. |
| **Confused** | Not known which of the above applies | Break the problem apart until the parts can be placed | A decision is missing or requirements contradict each other. Nothing can be built yet. |

Cynefin judges situations, not components. A service is placed by the hardest question it has to answer. One service can sit in two domains for two questions; then both are listed.

## Assessment

| Service | Domain | Why | Missing constraints | Action |
| --- | --- | --- | --- | --- |
| **Security: who may do what** | Confused, then Complicated | The permission matrix contradicts the role descriptions; four open decisions touch it. Once decided, a policy model is expert work with known patterns. | Leader names for members; self-assignment; report visibility; editing other people's articles; non-members with accounts | [[SKS-2]], [[SKS-4]], [[SKS-5]]; spike [[SKS-54]] |
| **Security: signing in** | Complex | Whether members cope with the login, and whether mail arrives, depends on people and on mail providers, not on analysis. | Login method; how accounts are created; whether one address can serve several people | [[SKS-7]]; spike [[SKS-53]] |
| **Web application: recording attendance** | Complex | Success is decided by whether leaders use it after training, on their phone, in their hall. That cannot be reasoned out. | Reception in the halls; who records when two lead; how long corrections stay possible | Mockups [[SKS-10]]; spike [[SKS-55]]; M1 with real leaders |
| **Web application: everything else** | Clear to Complicated | Lists, forms and filters with a component library. | Design decisions from the mockups | [[SKS-10]], M1 |
| **MembershipManager** | Complicated, partly Confused | Sequences are simple. Unclear is who counts as a person with an account and who administers. | Non-member trainees; who holds the administration role; how members get accounts; what is imported | [[SKS-2]], [[SKS-7]] |
| **TrainingManager** | Complicated | Many small rules about the life of a session; all can be decided by asking the committee. | Who may cancel and move; co-leads; sessions in the holidays; who generates a plan | [[SKS-3]] |
| **AttendanceManager** | Complicated | Merging commands from several phones and deciding what is held are known problems. The Complex part is in front of it, in the web application. | What makes a session held; who may record and correct, and until when; attendance for a session cancelled meanwhile | [[SKS-2]], [[SKS-3]] |
| **KnowledgeManager** | Complex | Whether members write, whether the commission reviews, and how disputes go is social. The specification gives a good enabling constraint: correct gross errors only. | Who may change other people's articles; delete and restore; approving one's own version; whether drafts are visible | [[SKS-5]]; M1 with authors and the commission |
| **NotificationManager** | Complicated, Complex for calendars | Rules for who is told what can be analysed. How calendar programs treat updates has to be tried. | Which messages the club wants; opt-out; delivery of invitations | M3; check [[SKS-8]] |
| **SchedulingEngine** | Complicated | Date arithmetic with known edge cases. | Source of public holidays and school holidays; exact slots; how break dates behave | [[SKS-3]] |
| **CountingEngine** | Confused, then Clear | The specification states a rule and then asks whether it holds. Once decided, it is counting. | Does leading count as a visit; do guests count; who sees what | [[SKS-4]] |
| **ContentEngine** | Complicated | Cleaning rich text safely and comparing versions is expert territory with good libraries; getting it wrong is a security hole. | Editor and stored format; what content is allowed | [[SKS-9]]; spike [[SKS-56]] |
| **RetentionEngine** | Confused | No retention period, no deletion rule and no applicable law has been confirmed. There is nothing to implement yet. | Everything: periods per kind of data, what leaving the club triggers, minors, consent | [[SKS-11]]. Until then: deactivate only, delete nothing. |
| **MemberAccess** | Clear | Stores and finds people and roles. | None | Build |
| **TrainingAccess** | Clear | Stores sessions, assignments and entries, with version numbers. | None | Build |
| **ArticleAccess** | Clear | Stores versions that never change. If the build-or-reuse check picks an existing wiki, this becomes Complicated. | Outcome of the build-or-reuse check | [[SKS-9]] |
| **MediaAccess** | Complicated | Upload handling, limits and delivery are known problems. The policy is missing. | Allowed types and sizes; total quota; where files live; consent | [[SKS-6]] |
| **SearchAccess** | Complicated | Database full-text search is well documented; Japanese terms in several spellings need to be tried. | Which spellings and scripts must match | Spike [[SKS-57]] |
| **MessageAccess** | Complicated, Complex for delivery | Sending mail is standard. Whether it arrives depends on the receiving providers. | Mail provider; sender domain | [[SKS-7]]; spike [[SKS-53]] |
| **DirectoryAccess** | Complex | Nobody has looked at what ClubDesk offers. The quality of its data is unknown. | Whether an interface exists; which fields; who owns the data | Probe [[SKS-8]] |
| **Audit** | Clear | Append a record per change. | Retention of the log | [[SKS-11]] |
| **Events** | Complicated | Storing events with the change and delivering them afterwards is a known pattern. | None | Build in M2 |
| **Configuration, Diagnostics** | Clear | | None | Build |
| **Deployment and operations** | Complicated technically, Complex in people | Compose, TLS and backup are known. Who runs it next year is not. | Host and provider; who operates; who owns the accounts; budget | [[SKS-7]]; spike [[SKS-58]] |

## What the assessment says

**Four services cannot be built yet because a constraint is missing, not because they are hard.** Security (who may do what), CountingEngine, RetentionEngine and parts of MembershipManager are Confused. Each waits for a decision of the club. These decisions are the critical path of the project, ahead of any technology question: [[SKS-2]], [[SKS-4]], [[SKS-5]], [[SKS-11]].

**Five questions are Complex and need a probe, not more analysis.** They define M0 and M1:

| Complex question | Probe | Milestone |
| --- | --- | --- |
| Will leaders record attendance on their phone in their hall? | Capture with poor reception [[SKS-55]]; clickable mock in the hands of leaders [[SKS-59]] | M0, M1 |
| Will members and the commission use the wiki as intended? | Clickable mock with authors and reviewers [[SKS-60]] | M1 |
| Can everyone sign in, and does mail arrive? | [[SKS-53]] | M0 |
| What does ClubDesk offer? | [[SKS-8]] | M0 |
| Can someone else run it? | Installation and restore by a second person [[SKS-58]] | M0 |

**The rest is Complicated or Clear.** It needs expertise and care, and the usual spikes to choose between known options: the contract pipeline ([[SKS-52]]), the policy model ([[SKS-54]]), the content pipeline ([[SKS-56]]), the search ([[SKS-57]]).

**Three Clear services sit near the cliff.** Audit, backup and the access services look so simple that they are easily assumed to work. If the audit can be edited, a backup was never restored, or version numbers are skipped "for now", the failure is sudden and total. Each gets an explicit test: history cannot be changed through the API ([[SKS-26]]), a restore has been carried out ([[SKS-18]]), a stale change is refused ([[SKS-24]]).

## Missing constraints, by who must provide them

| Provided by | Constraints | Task |
| --- | --- | --- |
| The committee | Slots, holidays, break dates, co-leads, what makes a session held, who cancels and corrects, self-assignment | [[SKS-2]], [[SKS-3]] |
| The board | Report visibility, counting rule, who administers, budget, retention periods, media consent | [[SKS-4]], [[SKS-6]], [[SKS-7]], [[SKS-11]] |
| The Technical Commission | Editing other people's articles, delete and restore, approving one's own version, visibility of drafts | [[SKS-5]] |
| The developer | Backend stack, login method, editor and format, storage, hosting | [[SKS-1]], [[SKS-9]], M0 spikes |
