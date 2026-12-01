# SocialLens risk register

Milestone 3 assessment. Likelihood and impact are qualitative. “Open” means the
risk remains despite existing controls. Proposed mitigations are planned work,
not completed activities.

| ID | Risk | Likelihood | Impact | Existing protection / evidence | Proposed mitigation | Status |
|---|---|---|---|---|---|---|
| R-01 | Backend cold starts | High | Medium | Free-tier startup delays observed; frontend offers retry after timeout. | Document warm-up delays; open the public API and retry before demonstrations. | Open; mitigated |
| R-02 | Free PostgreSQL expiration | High | High | Deployment expiration recorded as December 30, 2026. | Back up and migrate before that date; upgrade only if a budget is explicitly approved. | Open; deadline action required |
| R-03 | Accidental credential exposure | Low | High | Backend environment configuration and Git exclusions for local secrets. | Review diffs; rotate credentials when exposure is suspected and remove leaked material from circulation. | Open; controls implemented |
| R-04 | Image storage limits | Medium | Medium | Backend image validation and 5 MiB upload limit; Supabase persistent storage configured. | Confirm bucket size/MIME restrictions; monitor storage/egress and duplicate uploads. | Open; partially mitigated |
| R-05 | API integration issues | Medium | High | API/component and backend integration tests; production flows verified. | Keep API documentation aligned with actual authentication and multipart response/request formats. | Open; documentation drift remains |
| R-06 | Deployment failures | Medium | High | CI, peer-review requirement, Render CI-gated CD; successful deployments reported. Earlier health-check timeouts occurred. | Review checks and verify each release; use recovery procedure when needed. | Open; controls implemented |
| R-07 | Dependency vulnerabilities | Medium | High | CI includes npm and Python dependency audits. | Review audit findings and dependency updates; test fixes before merging. | Open; continuous review needed |
| R-08 | Limited application health monitoring | Medium | Medium | Render TCP monitoring and backend logs; public API verified manually. | Review logs and API responses; add application-level monitoring if needed. TCP alone does not prove database health. | Open; limited monitoring |
| R-09 | Limited team availability | Medium | Medium | Separate frontend/backend work and PR workflow. | Divide maintenance responsibilities, communicate blockers and keep handoff notes in Issues. | Open; coordination required |
| R-10 | Database data loss | Low | High | PostgreSQL separated from application containers; post/image persistence verified after manual backend redeployment. | Schedule exports and test restoration; retain media backups separately. Persistence is not a backup. | Open; backup/restore work proposed |

Sources: [deployment record](deployment/DEPLOYMENT.md),
[threat model](security/THREAT-MODEL.md), [SQA plan](quality/SQA_PLAN.md),
[metrics](METRICS-REPORT.md). Provider configuration and expiration dates are
reported deployment evidence, not rechecked during this documentation update.
