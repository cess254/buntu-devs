# SaaS Database Schema Catalog

This catalog defines the logical target schema for a multi-tenant helpdesk platform.  
All tenant-owned tables include `organization_id`.  
Common operational columns are assumed (`id`, `created_at`, `updated_at`, optional `deleted_at`, `metadata_json`).

## Tenant, Plan, and Billing
1. `organizations`: name, slug, status, region, owner_user_id.
2. `organization_domains`: organization_id, domain, is_primary, verified_at.
3. `organization_settings`: organization_id, timezone, locale, date_format, currency.
4. `organization_branding`: organization_id, logo_file_id, primary_color, secondary_color.
5. `organization_security_policies`: organization_id, password_policy_json, mfa_required, sso_required.
6. `organization_data_policies`: organization_id, retention_days, backup_policy_json.
7. `organization_business_hours`: organization_id, name, timezone, is_default.
8. `organization_business_hour_rules`: business_hours_id, weekday, start_time, end_time.
9. `organization_holidays`: organization_id, holiday_date, holiday_name.
10. `subscription_plans`: code, name, limits_json, monthly_price.
11. `organization_subscriptions`: organization_id, plan_id, status, renews_at.
12. `billing_accounts`: organization_id, provider, provider_customer_ref, billing_email.
13. `invoices`: billing_account_id, invoice_number, amount, currency, status, due_at.
14. `invoice_line_items`: invoice_id, sku, description, quantity, unit_price, total.
15. `payments`: invoice_id, provider, provider_payment_ref, amount, status, paid_at.
16. `payment_methods`: billing_account_id, provider, token_ref, brand, last4, expires_at.
17. `usage_meters`: organization_id, meter_key, period_start, period_end, value.
18. `organization_api_limits`: organization_id, requests_per_minute, burst_limit.
19. `feature_flags`: key, description, default_enabled.
20. `organization_feature_overrides`: organization_id, feature_flag_id, enabled.

## Identity, Users, Teams, and RBAC
21. `users`: organization_id, email, username, first_name, last_name, status, password_hash, last_login.
22. `user_profiles`: user_id, avatar_file_id, job_title, phone, bio.
23. `user_emails`: user_id, email, is_primary, is_verified, verified_at.
24. `user_phone_numbers`: user_id, phone, is_primary, is_verified.
25. `user_preferences`: user_id, notification_prefs_json, ui_prefs_json.
26. `user_status_history`: user_id, old_status, new_status, reason, changed_by.
27. `user_sessions`: user_id, session_key, ip_address, user_agent, expires_at, revoked_at.
28. `login_attempts`: organization_id, email, ip_address, success, failure_reason, attempted_at.
29. `mfa_methods`: user_id, method_type, secret_encrypted, enabled_at, disabled_at.
30. `mfa_recovery_codes`: mfa_method_id, code_hash, used_at.
31. `api_keys`: organization_id, user_id, key_hash, scopes_json, expires_at, revoked_at.
32. `oauth_clients`: organization_id, name, client_id, client_secret_hash, redirect_uris_json.
33. `oauth_authorizations`: oauth_client_id, user_id, scopes_json, code_hash, expires_at.
34. `oauth_tokens`: oauth_client_id, user_id, access_token_hash, refresh_token_hash, scopes_json, expires_at.
35. `roles`: organization_id, role_name, is_system_role, description.
36. `permissions`: permission_key, resource, action, description.
37. `role_permissions`: role_id, permission_id, effect.
38. `user_roles`: user_id, role_id, assigned_by, assigned_at.
39. `teams`: organization_id, team_name, description, default_queue_id.
40. `team_memberships`: team_id, user_id, member_role, joined_at.
41. `team_roles`: team_id, role_id.
42. `agent_profiles`: user_id, max_active_tickets, utilization_target.
43. `skill_definitions`: organization_id, skill_key, skill_name, description.
44. `agent_skill_memberships`: user_id, skill_definition_id, proficiency_level.
45. `user_presence`: user_id, presence_status, last_seen_at, current_channel.
46. `user_delegations`: organization_id, from_user_id, to_user_id, start_at, end_at, scope_json.
47. `user_invites`: organization_id, email, role_ids_json, invited_by, token_hash, expires_at.
48. `invite_audit`: user_invite_id, action, actor_user_id, action_at.

## Customer and Contact Domain
49. `customers`: organization_id, display_name, external_ref, status, owner_user_id.
50. `customer_contacts`: customer_id, name, email, phone, title, is_primary.
51. `customer_addresses`: customer_id, line1, city, state, country, postal_code.
52. `customer_identities`: customer_id, identity_type, identity_value, is_verified.
53. `customer_segments`: organization_id, segment_name, rules_json.
54. `customer_segment_members`: customer_segment_id, customer_id, added_at.
55. `customer_tags`: organization_id, tag_name, color.
56. `customer_tag_links`: customer_id, customer_tag_id, linked_by.

## Ticket Core
57. `ticket_queues`: organization_id, queue_name, team_id, channel, sla_policy_id.
58. `ticket_number_sequences`: organization_id, prefix, next_number, padding.
59. `ticket_statuses`: organization_id, status_key, label, is_terminal, sort_order.
60. `ticket_priorities`: organization_id, priority_key, label, severity.
61. `ticket_types`: organization_id, type_key, label.
62. `ticket_categories`: organization_id, category_name, parent_category_id.
63. `ticket_subcategories`: organization_id, category_id, subcategory_name.
64. `ticket_sources`: organization_id, source_key, label.
65. `tickets`: organization_id, ticket_number, title, description, status_id, priority_id, type_id, category_id, source_id, requester_id, creator_id, assignee_id, team_id, queue_id, due_at, resolved_at.
66. `ticket_descriptions`: ticket_id, body_format, body_text, body_html, language.
67. `tags`: organization_id, tag_name, color, is_system.
68. `ticket_tags`: ticket_id, tag_id, added_by, added_at.
69. `ticket_watchers`: ticket_id, user_id, watch_type, added_at.
70. `ticket_participants`: ticket_id, user_id, participant_role, added_at.
71. `ticket_links`: organization_id, from_ticket_id, to_ticket_id, link_type.
72. `ticket_assignments`: ticket_id, assignee_user_id, team_id, assigned_by, assigned_at.
73. `ticket_assignment_history`: ticket_id, old_assignee_id, new_assignee_id, old_team_id, new_team_id, reason, changed_by.
74. `ticket_state_transitions`: ticket_id, from_status_id, to_status_id, trigger_type, reason, performed_by, performed_at.
75. `ticket_reopen_events`: ticket_id, reopened_by, reason, reopened_at.
76. `ticket_checklists`: ticket_id, title, created_by.
77. `ticket_checklist_items`: ticket_checklist_id, item_title, is_completed, completed_by, sort_order.
78. `ticket_tasks`: ticket_id, task_title, task_status, priority, due_at, created_by.
79. `ticket_task_assignees`: ticket_task_id, user_id, assigned_at.
80. `ticket_time_entries`: ticket_id, user_id, started_at, ended_at, duration_seconds, billable.
81. `ticket_merge_events`: organization_id, primary_ticket_id, merged_ticket_id, merged_by, merged_at.
82. `ticket_split_events`: organization_id, source_ticket_id, new_ticket_id, split_by, split_at.
83. `ticket_duplicates`: ticket_id, duplicate_of_ticket_id, score, detected_at.
84. `ticket_spam_signals`: ticket_id, signal_type, score, details_json.
85. `ticket_sentiment_scores`: ticket_id, sentiment_label, score, model_version.
86. `ticket_language_detections`: ticket_id, language_code, confidence.
87. `ticket_ai_labels`: ticket_id, label_type, label_value, confidence, model_version.

## SLA, Workflow, and Approval
88. `sla_policies`: organization_id, policy_name, business_hours_id, first_response_target_min, resolution_target_min.
89. `sla_policy_rules`: sla_policy_id, priority_id, channel, first_response_target_min, resolution_target_min.
90. `ticket_sla_bindings`: ticket_id, sla_policy_id, bound_by, bound_at.
91. `ticket_sla_timers`: ticket_id, metric_key, started_at, paused_at, breached_at, stopped_at.
92. `ticket_sla_events`: ticket_id, metric_key, event_type, event_at, data_json.
93. `ticket_sla_breaches`: ticket_id, metric_key, breached_at, minutes_over_target.
94. `workflow_definitions`: organization_id, workflow_name, entity_type, version, is_active.
95. `workflow_states`: workflow_definition_id, state_key, label, state_type, sort_order.
96. `workflow_transitions`: workflow_definition_id, from_state_id, to_state_id, transition_name, is_manual, is_automatic.
97. `workflow_transition_guards`: workflow_transition_id, guard_type, config_json, sort_order.
98. `workflow_transition_actions`: workflow_transition_id, action_type, config_json, sort_order.
99. `workflow_bindings`: organization_id, entity_type, selector_json, workflow_definition_id.
100. `ticket_approvals`: ticket_id, status, requested_by, requested_at, resolved_at.
101. `ticket_approval_steps`: ticket_approval_id, step_order, approver_user_id, approver_team_id, status, decided_at.
102. `ticket_approval_votes`: ticket_approval_step_id, voter_user_id, decision, comment, voted_at.

## Comments, Conversations, and Messaging
103. `comment_threads`: organization_id, ticket_id, channel, is_internal.
104. `comments`: organization_id, comment_thread_id, ticket_id, author_user_id, author_type, body_text, body_html, visibility, parent_comment_id.
105. `comment_edits`: comment_id, edited_by, old_body_hash, new_body_hash, edited_at.
106. `comment_mentions`: comment_id, mentioned_user_id, resolved_at.
107. `comment_reactions`: comment_id, user_id, reaction_type, created_at.
108. `conversations`: organization_id, ticket_id, channel, external_ref, status.
109. `conversation_participants`: conversation_id, participant_type, user_id, external_contact_id, joined_at, left_at.
110. `conversation_messages`: conversation_id, sender_type, sender_user_id, external_contact_id, message_type, body_text, body_html, sent_at.
111. `conversation_message_edits`: conversation_message_id, edited_by_user_id, old_body_hash, new_body_hash, edited_at.
112. `conversation_message_reactions`: conversation_message_id, user_id, reaction_type, reacted_at.
113. `conversation_attachments`: conversation_message_id, file_object_id, uploaded_at.
114. `canned_response_folders`: organization_id, folder_name, created_by.
115. `canned_responses`: organization_id, canned_response_folder_id, title, body_text, body_html, created_by.
116. `chat_sessions`: organization_id, ticket_id, requester_contact_id, agent_user_id, status, started_at, ended_at.
117. `chat_typing_events`: chat_session_id, user_id, is_typing, recorded_at.
118. `email_mailboxes`: organization_id, email_address, provider, credentials_ref, status, last_sync_at.
119. `email_threads`: organization_id, ticket_id, email_mailbox_id, subject, external_thread_id.
120. `email_messages`: email_thread_id, message_id_header, direction, from_email, to_emails_json, cc_emails_json, subject, body_text, body_html, sent_at, received_at.
121. `email_message_attachments`: email_message_id, file_object_id.
122. `sms_messages`: organization_id, ticket_id, provider, direction, from_number, to_number, body, status, sent_at.

## Automation and Scheduling
123. `automation_rules`: organization_id, rule_name, description, event_type, is_active, priority, created_by.
124. `automation_rule_versions`: automation_rule_id, version, definition_json, published_by, published_at.
125. `automation_triggers`: automation_rule_version_id, trigger_type, config_json.
126. `automation_conditions`: automation_rule_version_id, field, operator, value_json, condition_group, sort_order.
127. `automation_actions`: automation_rule_version_id, action_type, config_json, sort_order.
128. `automation_runs`: organization_id, automation_rule_id, trigger_event_id, status, started_at, ended_at, error_message.
129. `automation_run_steps`: automation_run_id, step_type, status, input_json, output_json, started_at, ended_at.
130. `automation_dead_letter`: organization_id, trigger_event_id, rule_id, error_type, error_message, retry_count, next_retry_at.
131. `scheduled_jobs`: organization_id, job_type, cron_expression, payload_json, is_active, last_run_at, next_run_at.
132. `scheduled_job_runs`: scheduled_job_id, status, started_at, ended_at, error_message.

## Integrations, Webhooks, and Events
133. `webhooks`: organization_id, webhook_name, target_url, signing_secret, timeout_seconds, status.
134. `webhook_subscriptions`: webhook_id, event_type, filter_json.
135. `webhook_deliveries`: webhook_id, event_id, status, http_status, response_body_hash, delivered_at.
136. `webhook_delivery_attempts`: webhook_delivery_id, attempt_number, started_at, ended_at, error_message.
137. `integration_providers`: provider_key, provider_name, category, auth_type, config_schema_json.
138. `integration_connections`: organization_id, integration_provider_id, connection_name, credentials_ref, status, settings_json.
139. `integration_sync_jobs`: integration_connection_id, job_type, payload_json, status, scheduled_at.
140. `integration_sync_runs`: integration_sync_job_id, status, started_at, ended_at, result_json.
141. `integration_mapping_rules`: integration_connection_id, source_object, target_object, mapping_json.
142. `integration_event_logs`: integration_connection_id, direction, event_type, external_id, payload_hash, processed_at, status.
143. `event_store`: organization_id, event_type, aggregate_type, aggregate_id, payload_json, occurred_at, event_version.
144. `outbound_events`: organization_id, event_store_id, channel, status, published_at.
145. `inbound_events`: organization_id, source, event_type, external_event_id, payload_json, received_at, processed_at, status.
146. `idempotency_keys`: organization_id, key, request_hash, response_hash, expires_at.

## Knowledge Base, Analytics, AI, and Compliance
147. `kb_spaces`: organization_id, space_name, slug, visibility, default_locale.
148. `kb_categories`: kb_space_id, category_name, slug, parent_id, sort_order.
149. `kb_articles`: kb_space_id, kb_category_id, title, slug, status, author_id, current_revision_id, published_at.
150. `kb_article_revisions`: kb_article_id, revision_number, title, body_markdown, body_html, change_note, author_id.
151. `kb_article_feedback`: kb_article_id, user_id, contact_id, rating, comment, created_at.
152. `kb_article_views`: kb_article_id, viewer_user_id, viewer_contact_id, source, viewed_at.
153. `kb_search_queries`: organization_id, query_text, language_code, results_count, searched_at.
154. `kb_search_clicks`: kb_search_query_id, kb_article_id, position, clicked_at.
155. `csat_surveys`: organization_id, survey_name, trigger_event, question_text, is_active.
156. `csat_responses`: csat_survey_id, ticket_id, respondent_contact_id, score, comment, responded_at.
157. `analytics_snapshots_hourly`: organization_id, bucket_start, metric_key, dimensions_json, value_numeric.
158. `analytics_snapshots_daily`: organization_id, bucket_date, metric_key, dimensions_json, value_numeric.
159. `analytics_ticket_facts`: organization_id, ticket_id, created_date, resolved_date, first_response_seconds, resolution_seconds, sla_breached, csat_score.
160. `analytics_agent_facts`: organization_id, user_id, bucket_date, tickets_assigned, tickets_resolved, avg_response_seconds, avg_resolution_seconds.
161. `analytics_sla_facts`: organization_id, bucket_date, sla_policy_id, total_tickets, breached_tickets, compliance_pct.
162. `dashboard_definitions`: organization_id, dashboard_name, layout_json, created_by.
163. `dashboard_widgets`: dashboard_definition_id, widget_type, query_json, position_json.
164. `saved_reports`: organization_id, report_name, report_type, filters_json, schedule_json, created_by.
165. `report_runs`: saved_report_id, status, started_at, ended_at, output_file_id, error_message.
166. `ai_prompt_templates`: organization_id, template_key, model_name, prompt_text, variables_json, is_active.
167. `ai_inference_requests`: organization_id, feature_key, model_name, prompt_hash, input_json, requested_by, status.
168. `ai_inference_results`: ai_inference_request_id, output_json, confidence_score, token_usage_json, latency_ms, completed_at.
169. `ai_ticket_summaries`: ticket_id, summary_text, model_name, generated_at.
170. `ai_reply_suggestions`: ticket_id, suggestion_text, model_name, confidence_score, generated_at.
171. `audit_logs`: organization_id, actor_user_id, action_key, resource_type, resource_id, ip_address, user_agent, created_at.
172. `audit_log_diffs`: audit_log_id, field_name, old_value_hash, new_value_hash.
173. `security_events`: organization_id, event_type, severity, actor_user_id, target_user_id, ip_address, details_json, occurred_at.
174. `rate_limit_buckets`: scope_key, window_start, window_seconds, request_count, blocked_count.
175. `abuse_flags`: organization_id, entity_type, entity_id, flag_type, score, reason, created_at, resolved_at.
176. `data_access_logs`: organization_id, user_id, resource_type, resource_id, access_type, ip_address, accessed_at.
177. `data_export_jobs`: organization_id, requested_by, scope_json, status, file_object_id, requested_at, completed_at.
178. `data_deletion_requests`: organization_id, subject_type, subject_id, requested_by, status, requested_at, completed_at.
179. `legal_holds`: organization_id, hold_name, scope_json, created_by, start_at, end_at, status.
180. `retention_jobs`: organization_id, job_type, scope_json, status, started_at, ended_at.
181. `file_objects`: organization_id, storage_provider, bucket_name, object_key, content_type, size_bytes, checksum, encrypted.
182. `file_variants`: file_object_id, variant_type, width, height, size_bytes, object_key.
183. `file_access_tokens`: file_object_id, token_hash, expires_at, created_by.
184. `malware_scan_jobs`: file_object_id, provider, status, submitted_at, completed_at.
185. `malware_scan_results`: malware_scan_job_id, verdict, engine, signature, details_json.
186. `background_jobs`: organization_id, queue_name, job_type, payload_json, status, scheduled_at, started_at, finished_at.
187. `background_job_attempts`: background_job_id, attempt_number, status, error_message, started_at, finished_at.
188. `dead_letter_jobs`: background_job_id, error_type, error_message, failed_at.
189. `service_health_checks`: service_name, status, checked_at, details_json.
190. `schema_migrations_audit`: app_name, migration_name, applied_by, applied_at.
