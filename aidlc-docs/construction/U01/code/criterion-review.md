# U01 criterion review · 16 December 2026

Apply the [four approved exceptions](../../plans/U01-scope-review.md) to US-05, 09–11, 13, 25, 26 and 40. Each row retains the original evidence. No entire story passed by deferral.

All 176 original IDs were matched to the [story text and December amendments](../../../inception/user-stories/stories.md) and the 41 ranges in the [review](gate-review.md). The requirements column follows each original story. Apply the [8090 decisions](../../../inception/requirements/requirements.md#8090-scope-decision--16-december-2026) before judging it. The paths under tests/ are starting points from the story index, checked for existence. A mapped file does not establish assertion coverage. Open means no complete criterion-level verdict. No blanket passes or scope waivers.

Additional direct evidence comes from api/test_trip_actions.py, property/test_properties.py and integration/test_8090_wire.py. See [verification](implementation-verification.md) for the distinction between local, hosted and live evidence.

| ID | Story requirements | Review under tests/ | Evidence or gap |
|---|---|---|---|
| US-01.AC1 | FR-01, FR-10, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-01.AC2 | FR-01, FR-10, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-01.AC3 | FR-01, FR-10, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-01.AC4 | FR-01, FR-10, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-01.AC5 | FR-01, FR-10, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-02.AC1 | FR-02, FR-27, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-02.AC2 | FR-02, FR-27, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-02.AC3 | FR-02, FR-27, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-02.AC4 | FR-02, FR-27, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-02.AC5 | FR-02, FR-27, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-03.AC1 | FR-04, FR-05, FR-28, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-03.AC2 | FR-04, FR-05, FR-28, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-03.AC3 | FR-04, FR-05, FR-28, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-03.AC4 | FR-04, FR-05, FR-28, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-04.AC1 | FR-06, FR-09, FR-28, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-04.AC2 | FR-06, FR-09, FR-28, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-04.AC3 | FR-06, FR-09, FR-28, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-04.AC4 | FR-06, FR-09, FR-28, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-04.AC5 | FR-06, FR-09, FR-28, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-05.AC1 | FR-07, FR-17, FR-22 | integration/test_coordinated_mvp.py | Live gap. Rome repeated a site and missed a class. |
| US-05.AC2 | FR-07, FR-17, FR-22 | integration/test_coordinated_mvp.py | Live gap. Duplicate packages survived the final count. |
| US-05.AC3 | FR-07, FR-17, FR-22 | integration/test_coordinated_mvp.py | Open. Verify the amended outcome. |
| US-05.AC4 | FR-07, FR-17, FR-22 | integration/test_coordinated_mvp.py | Open. Verify the amended outcome. |
| US-06.AC1 | FR-08, FR-09 | integration/test_coordinated_mvp.py | Partial. Generated transfer checks cover both schedule modes. |
| US-06.AC2 | FR-08, FR-09 | integration/test_coordinated_mvp.py | Open. Verify the amended outcome. |
| US-06.AC3 | FR-08, FR-09 | integration/test_coordinated_mvp.py | Open. Verify the amended outcome. |
| US-06.AC4 | FR-08, FR-09 | integration/test_coordinated_mvp.py | Open. Verify the amended outcome. |
| US-06.AC5 | FR-08, FR-09 | integration/test_coordinated_mvp.py | Open. Verify the amended outcome. |
| US-06.AC6 | FR-08, FR-09 | integration/test_coordinated_mvp.py | Open. Verify the amended outcome. |
| US-07.AC1 | FR-10, FR-22, FR-25 | unit/test_costs.py, unit/test_group_budget_properties.py | Open. Verify the amended outcome. |
| US-07.AC2 | FR-10, FR-22, FR-25 | unit/test_costs.py, unit/test_group_budget_properties.py | Open. Verify the amended outcome. |
| US-07.AC3 | FR-10, FR-22, FR-25 | unit/test_costs.py, unit/test_group_budget_properties.py | Open. Verify the amended outcome. |
| US-07.AC4 | FR-10, FR-22, FR-25 | unit/test_costs.py, unit/test_group_budget_properties.py | Open. Verify the amended outcome. |
| US-07.AC5 | FR-10, FR-22, FR-25 | unit/test_costs.py, unit/test_group_budget_properties.py | Open. Verify the amended outcome. |
| US-08.AC1 | FR-12, FR-13, NFR-02 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-08.AC2 | FR-12, FR-13, NFR-02 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-08.AC3 | FR-12, FR-13, NFR-02 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-09.AC1 | FR-13, FR-03, FR-04, FR-06, FR-14, NFR-06 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Open. Verify the amended outcome. |
| US-09.AC2 | FR-13, FR-03, FR-04, FR-06, FR-14, NFR-06 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Open. Verify the amended outcome. |
| US-09.AC3 | FR-13, FR-03, FR-04, FR-06, FR-14, NFR-06 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Open. Offline swaps do not establish successful live substitution. |
| US-09.AC4 | FR-13, FR-03, FR-04, FR-06, FR-14, NFR-06 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Open. Verify the amended outcome. |
| US-09.AC5 | FR-13, FR-03, FR-04, FR-06, FR-14, NFR-06 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Open. Verify the amended outcome. |
| US-10.AC1 | FR-13, FR-03, FR-07 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Open. Verify the amended outcome. |
| US-10.AC2 | FR-13, FR-03, FR-07 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Open. Verify the amended outcome. |
| US-10.AC3 | FR-13, FR-03, FR-07 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Open. Verify the amended outcome. |
| US-11.AC1 | FR-14, FR-13 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Open. Verify the amended outcome. |
| US-11.AC2 | FR-14, FR-13 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Open. Verify the amended outcome. |
| US-11.AC3 | FR-14, FR-13 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Open. Verify the amended outcome. |
| US-11.AC4 | FR-14, FR-13 | integration/test_8090_wire.py, api/test_conversation_integrity.py | Open. Verify the amended outcome. |
| US-12.AC1 | FR-15, FR-04, FR-17, NFR-02, NFR-06 | integration/test_identity.py, unit/test_workspace_recovery.py | Open. Verify the amended outcome. |
| US-12.AC2 | FR-15, FR-04, FR-17, NFR-02, NFR-06 | integration/test_identity.py, unit/test_workspace_recovery.py | Partial. Rome missed the separate 35 s objective. Check amended bounds. |
| US-12.AC3 | FR-15, FR-04, FR-17, NFR-02, NFR-06 | integration/test_identity.py, unit/test_workspace_recovery.py | Open. Verify the amended outcome. |
| US-12.AC4 | FR-15, FR-04, FR-17, NFR-02, NFR-06 | integration/test_identity.py, unit/test_workspace_recovery.py | Open. Verify the amended outcome. |
| US-12.AC5 | FR-15, FR-04, FR-17, NFR-02, NFR-06 | integration/test_identity.py, unit/test_workspace_recovery.py | Open. Verify the amended outcome. |
| US-13.AC1 | FR-16, FR-06, FR-15, NFR-02, NFR-03, NFR-06 | integration/test_identity.py, unit/test_workspace_recovery.py | Open. Verify the amended outcome. |
| US-13.AC2 | FR-16, FR-06, FR-15, NFR-02, NFR-03, NFR-06 | integration/test_identity.py, unit/test_workspace_recovery.py | Open. Check temporary data cleanup separately from FR-16 guest expiry. |
| US-13.AC3 | FR-16, FR-06, FR-15, NFR-02, NFR-03, NFR-06 | integration/test_identity.py, unit/test_workspace_recovery.py | Partial. Cross-owner save rejected. Guest expiry deferred. Other access checks remain in scope. |
| US-13.AC4 | FR-16, FR-06, FR-15, NFR-02, NFR-03, NFR-06 | integration/test_identity.py, unit/test_workspace_recovery.py | Open. Verify the amended outcome. |
| US-13.AC5 | FR-16, FR-06, FR-15, NFR-02, NFR-03, NFR-06 | integration/test_identity.py, unit/test_workspace_recovery.py | Partial. Stale saves rejected in test_trip_actions. |
| US-14.AC1 | FR-17, FR-21, NFR-04 | api/test_browser_contracts.py, api/test_voice.py | Partial. Start page only at 1280 and 391 CSS px. |
| US-14.AC2 | FR-17, FR-21, NFR-04 | api/test_browser_contracts.py, api/test_voice.py | Partial. Textbox to microphone only. |
| US-14.AC3 | FR-17, FR-21, NFR-04 | api/test_browser_contracts.py, api/test_voice.py | Partial. Typed entry only, no denial test. |
| US-14.AC4 | FR-17, FR-21, NFR-04 | api/test_browser_contracts.py, api/test_voice.py | Open. Native browser matrix pending. |
| US-15.AC1 | FR-18, NFR-02, NFR-04 | integration/test_exports_evaluation.py | Open. Check actual fixtures and anonymous results. |
| US-15.AC2 | FR-18, NFR-02, NFR-04 | integration/test_exports_evaluation.py | Partial. Generated projection excludes private fields. Check full export. |
| US-15.AC3 | FR-18, NFR-02, NFR-04 | integration/test_exports_evaluation.py | Open. Check actual fixtures and anonymous results. |
| US-15.AC4 | FR-18, NFR-02, NFR-04 | integration/test_exports_evaluation.py | Open. Check actual fixtures and anonymous results. |
| US-16.AC1 | FR-19, FR-18, NFR-04 | integration/test_exports_evaluation.py | Open. Check actual fixtures and anonymous results. |
| US-16.AC2 | FR-19, FR-18, NFR-04 | integration/test_exports_evaluation.py | Open. Check actual fixtures and anonymous results. |
| US-16.AC3 | FR-19, FR-18, NFR-04 | integration/test_exports_evaluation.py | Open. Check actual fixtures and anonymous results. |
| US-16.AC4 | FR-19, FR-18, NFR-04 | integration/test_exports_evaluation.py | Open. Check actual fixtures and anonymous results. |
| US-16.AC5 | FR-19, FR-18, NFR-04 | integration/test_exports_evaluation.py | Open. Check actual fixtures and anonymous results. |
| US-16.AC6 | FR-19, FR-18, NFR-04 | integration/test_exports_evaluation.py | Partial. Empty ratio returns None. Real cases outstanding. |
| US-17.AC1 | FR-18, FR-16, FR-27, NFR-02 | integration/test_identity.py, unit/test_workspace_recovery.py | Pending post-demo evidence. Preserve current data. |
| US-17.AC2 | FR-18, FR-16, FR-27, NFR-02 | integration/test_identity.py, unit/test_workspace_recovery.py | Pending post-demo evidence. Preserve current data. |
| US-17.AC3 | FR-18, FR-16, FR-27, NFR-02 | integration/test_identity.py, unit/test_workspace_recovery.py | Pending post-demo evidence. Preserve current data. |
| US-18.AC1 | FR-20, NFR-02 | integration/test_identity.py | Conditional. Guest access replaces required onboarding. Review enabled paths. |
| US-18.AC2 | FR-20, NFR-02 | integration/test_identity.py | Conditional. Guest access replaces required onboarding. Review enabled paths. |
| US-18.AC3 | FR-20, NFR-02 | integration/test_identity.py | Conditional. Guest access replaces required onboarding. Review enabled paths. |
| US-18.AC4 | FR-20, NFR-02 | integration/test_identity.py | Conditional. Guest access replaces required onboarding. Review enabled paths. |
| US-19.AC1 | FR-20, FR-16, NFR-02 | integration/test_identity.py | Conditional. Guest access replaces required onboarding. Review enabled paths. |
| US-19.AC2 | FR-20, FR-16, NFR-02 | integration/test_identity.py | Conditional. Guest access replaces required onboarding. Review enabled paths. |
| US-19.AC3 | FR-20, FR-16, NFR-02 | integration/test_identity.py | Conditional. Guest access replaces required onboarding. Review enabled paths. |
| US-19.AC4 | FR-20, FR-16, NFR-02 | integration/test_identity.py | Conditional. Guest access replaces required onboarding. Review enabled paths. |
| US-20.AC1 | FR-20, FR-02, NFR-02 | integration/test_identity.py | Conditional. Guest access replaces required onboarding. Review enabled paths. |
| US-20.AC2 | FR-20, FR-02, NFR-02 | integration/test_identity.py | Conditional. Guest access replaces required onboarding. Review enabled paths. |
| US-20.AC3 | FR-20, FR-02, NFR-02 | integration/test_identity.py | Conditional. Guest access replaces required onboarding. Review enabled paths. |
| US-20.AC4 | FR-20, FR-02, NFR-02 | integration/test_identity.py | Conditional. Guest access replaces required onboarding. Review enabled paths. |
| US-21.AC1 | FR-21, FR-02, FR-17, NFR-02, NFR-04 | api/test_browser_contracts.py, api/test_voice.py | Open. Check speech and fallback on supported desktops. |
| US-21.AC2 | FR-21, FR-02, FR-17, NFR-02, NFR-04 | api/test_browser_contracts.py, api/test_voice.py | Open. Check speech and fallback on supported desktops. |
| US-21.AC3 | FR-21, FR-02, FR-17, NFR-02, NFR-04 | api/test_browser_contracts.py, api/test_voice.py | Open. Check speech and fallback on supported desktops. |
| US-21.AC4 | FR-21, FR-02, FR-17, NFR-02, NFR-04 | api/test_browser_contracts.py, api/test_voice.py | Open. Check speech and fallback on supported desktops. |
| US-21.AC5 | FR-21, FR-02, FR-17, NFR-02, NFR-04 | api/test_browser_contracts.py, api/test_voice.py | Open. Check speech and fallback on supported desktops. |
| US-22.AC1 | FR-03, FR-04, FR-28, FR-15, NFR-02, NFR-06 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-22.AC2 | FR-03, FR-04, FR-28, FR-15, NFR-02, NFR-06 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-22.AC3 | FR-03, FR-04, FR-28, FR-15, NFR-02, NFR-06 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-22.AC4 | FR-03, FR-04, FR-28, FR-15, NFR-02, NFR-06 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-22.AC5 | FR-03, FR-04, FR-28, FR-15, NFR-02, NFR-06 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-22.AC6 | FR-03, FR-04, FR-28, FR-15, NFR-02, NFR-06 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-23.AC1 | FR-28, FR-09, FR-05, FR-06, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-23.AC2 | FR-28, FR-09, FR-05, FR-06, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-23.AC3 | FR-28, FR-09, FR-05, FR-06, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-23.AC4 | FR-28, FR-09, FR-05, FR-06, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-23.AC5 | FR-28, FR-09, FR-05, FR-06, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-23.AC6 | FR-28, FR-09, FR-05, FR-06, NFR-02 | integration/test_discovery.py, unit/test_venue_quality.py | Open. Verify the amended outcome. |
| US-24.AC1 | FR-22, FR-03, FR-04, FR-10 | integration/test_preview_workflow.py | Open. Verify the amended outcome. |
| US-24.AC2 | FR-22, FR-03, FR-04, FR-10 | integration/test_preview_workflow.py | Open. Verify the amended outcome. |
| US-24.AC3 | FR-22, FR-03, FR-04, FR-10 | integration/test_preview_workflow.py | Open. Verify the amended outcome. |
| US-24.AC4 | FR-22, FR-03, FR-04, FR-10 | integration/test_preview_workflow.py | Open. Verify the amended outcome. |
| US-25.AC1 | FR-22, FR-10, FR-07, FR-08, FR-06 | integration/test_coordinated_mvp.py | Open. Verify the amended outcome. |
| US-25.AC2 | FR-22, FR-10, FR-07, FR-08, FR-06 | integration/test_coordinated_mvp.py | Open. Verify the amended outcome. |
| US-25.AC3 | FR-22, FR-10, FR-07, FR-08, FR-06 | integration/test_coordinated_mvp.py | Open. Verify the amended outcome. |
| US-25.AC4 | FR-22, FR-10, FR-07, FR-08, FR-06 | integration/test_coordinated_mvp.py | Open. Verify the amended outcome. |
| US-26.AC1 | FR-23, FR-22, NFR-02 | integration/test_geography.py | Partial. London resolved 11 of 12 distinct locations. |
| US-26.AC2 | FR-23, FR-22, NFR-02 | integration/test_geography.py | Partial. Alias and city tests do not establish all pin accuracy. |
| US-26.AC3 | FR-23, FR-22, NFR-02 | integration/test_geography.py | Open. Verify the amended outcome. |
| US-26.AC4 | FR-23, FR-22, NFR-02 | integration/test_geography.py | Open. Verify the amended outcome. |
| US-27.AC1 | FR-29, FR-13 | integration/test_geography.py | Deferred for 8090. |
| US-27.AC2 | FR-29, FR-13 | integration/test_geography.py | Deferred for 8090. |
| US-27.AC3 | FR-29, FR-13 | integration/test_geography.py | Deferred for 8090. |
| US-27.AC4 | FR-29, FR-13 | integration/test_geography.py | Deferred for 8090. |
| US-28.AC1 | FR-24, FR-03, NFR-02 | integration/test_geography.py | Deferred for 8090. |
| US-28.AC2 | FR-24, FR-03, NFR-02 | integration/test_geography.py | Deferred for 8090. |
| US-28.AC3 | FR-24, FR-03, NFR-02 | integration/test_geography.py | Deferred for 8090. |
| US-28.AC4 | FR-24, FR-03, NFR-02 | integration/test_geography.py | Deferred for 8090. |
| US-28.AC5 | FR-24, FR-03, NFR-02 | integration/test_geography.py | Deferred for 8090. |
| US-29.AC1 | FR-24, FR-03, FR-13, NFR-06 | integration/test_geography.py | Deferred for 8090. |
| US-29.AC2 | FR-24, FR-03, FR-13, NFR-06 | integration/test_geography.py | Deferred for 8090. |
| US-29.AC3 | FR-24, FR-03, FR-13, NFR-06 | integration/test_geography.py | Deferred for 8090. |
| US-29.AC4 | FR-24, FR-03, FR-13, NFR-06 | integration/test_geography.py | Deferred for 8090. |
| US-30.AC1 | FR-13, FR-12, FR-08, FR-25 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-30.AC2 | FR-13, FR-12, FR-08, FR-25 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-30.AC3 | FR-13, FR-12, FR-08, FR-25 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-30.AC4 | FR-13, FR-12, FR-08, FR-25 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-31.AC1 | FR-25, FR-13, FR-10, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-31.AC2 | FR-25, FR-13, FR-10, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-31.AC3 | FR-25, FR-13, FR-10, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-32.AC1 | FR-25, FR-10, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-32.AC2 | FR-25, FR-10, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-32.AC3 | FR-25, FR-10, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-32.AC4 | FR-25, FR-10, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-33.AC1 | FR-25, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-33.AC2 | FR-25, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-33.AC3 | FR-25, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-34.AC1 | FR-26, NFR-02, NFR-04 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-34.AC2 | FR-26, NFR-02, NFR-04 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-34.AC3 | FR-26, NFR-02, NFR-04 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-34.AC4 | FR-26, NFR-02, NFR-04 | integration/test_exports_evaluation.py | Open. Prior imports do not certify this build. |
| US-35.AC1 | FR-14, FR-16, FR-03, FR-04, FR-01, FR-02, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-35.AC2 | FR-14, FR-16, FR-03, FR-04, FR-01, FR-02, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-35.AC3 | FR-14, FR-16, FR-03, FR-04, FR-01, FR-02, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-35.AC4 | FR-14, FR-16, FR-03, FR-04, FR-01, FR-02, NFR-02 | api/test_advisor.py, integration/test_8090_wire.py | Open. Verify the amended outcome. |
| US-36.AC1 | FR-12, FR-27, FR-16, NFR-02 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-36.AC2 | FR-12, FR-27, FR-16, NFR-02 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-36.AC3 | FR-12, FR-27, FR-16, NFR-02 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-37.AC1 | FR-12, FR-27, FR-16, NFR-02 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-37.AC2 | FR-12, FR-27, FR-16, NFR-02 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-37.AC3 | FR-12, FR-27, FR-16, NFR-02 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-37.AC4 | FR-12, FR-27, FR-16, NFR-02 | integration/test_exports_evaluation.py, integration/test_planning.py | Open. Verify the amended outcome. |
| US-38.AC1 | FR-27, FR-16, FR-02, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-38.AC2 | FR-27, FR-16, FR-02, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-38.AC3 | FR-27, FR-16, FR-02, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-38.AC4 | FR-27, FR-16, FR-02, NFR-02 | integration/test_exports_evaluation.py | Open. Verify the amended outcome. |
| US-39.AC1 | FR-27, NFR-02 | integration/test_exports_evaluation.py | Deferred for 8090. |
| US-39.AC2 | FR-27, NFR-02 | integration/test_exports_evaluation.py | Deferred for 8090. |
| US-39.AC3 | FR-27, NFR-02 | integration/test_exports_evaluation.py | Deferred for 8090. |
| US-40.AC1 | FR-20, FR-16, FR-27, NFR-02 | integration/test_identity.py, unit/test_workspace_recovery.py | Open. Verify the amended outcome. |
| US-40.AC2 | FR-20, FR-16, FR-27, NFR-02 | integration/test_identity.py, unit/test_workspace_recovery.py | Open. Verify the amended outcome. |
| US-40.AC3 | FR-20, FR-16, FR-27, NFR-02 | integration/test_identity.py, unit/test_workspace_recovery.py | Open. Verify the amended outcome. |
| US-40.AC4 | FR-20, FR-16, FR-27, NFR-02 | integration/test_identity.py, unit/test_workspace_recovery.py | Open. Verify the amended outcome. |
| US-41.AC1 | FR-11, FR-10, FR-13, NFR-06 | unit/test_costs.py, unit/test_group_budget_properties.py | Open. Verify the amended outcome. |
| US-41.AC2 | FR-11, FR-10, FR-13, NFR-06 | unit/test_costs.py, unit/test_group_budget_properties.py | Open. Verify the amended outcome. |
| US-41.AC3 | FR-11, FR-10, FR-13, NFR-06 | unit/test_costs.py, unit/test_group_budget_properties.py | Open. Verify the amended outcome. |
| US-41.AC4 | FR-11, FR-10, FR-13, NFR-06 | unit/test_costs.py, unit/test_group_budget_properties.py | Open. Verify the amended outcome. |
| US-41.AC5 | FR-11, FR-10, FR-13, NFR-06 | unit/test_costs.py, unit/test_group_budget_properties.py | Open. Verify the amended outcome. |
| US-41.AC6 | FR-11, FR-10, FR-13, NFR-06 | unit/test_costs.py, unit/test_group_budget_properties.py | Open. Verify the amended outcome. |
