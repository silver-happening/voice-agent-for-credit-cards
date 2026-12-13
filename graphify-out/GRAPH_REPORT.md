# Graph Report - dhwani-p1-web  (2026-12-13)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 4269 nodes · 8044 edges · 276 communities (259 shown, 17 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 678 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `dc23fc99`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Community 0
- Community 1
- Community 2
- Community 3
- Community 4
- Community 5
- Community 6
- Community 7
- Community 8
- Community 9
- Community 10
- Community 11
- Community 12
- Community 13
- Community 14
- Community 15
- Community 16
- Community 17
- Community 18
- Community 19
- Community 20
- Community 21
- Community 22
- Community 23
- Community 24
- Community 25
- Community 26
- Community 27
- Community 28
- Community 29
- Community 30
- Community 31
- Community 32
- Community 33
- Community 34
- Community 35
- Community 36
- Community 37
- Community 38
- Community 39
- Community 40
- Community 41
- Community 42
- Community 43
- Community 44
- Community 45
- Community 46
- Community 47
- Community 48
- Community 49
- Community 50
- Community 51
- Community 52
- Community 53
- Community 54
- Community 55
- Community 56
- Community 57
- Community 58
- Community 59
- Community 60
- Community 61
- Community 62
- Community 63
- Community 64
- Community 65
- Community 66
- Community 67
- Community 68
- Community 69
- Community 70
- Community 71
- Community 72
- Community 73
- Community 74
- Community 75
- Community 76
- Community 77
- Community 78
- Community 79
- Community 80
- Community 81
- Community 82
- Community 83
- Community 84
- Community 85
- Community 86
- Community 87
- Community 88
- Community 89
- Community 90
- Community 91
- Community 92
- Community 93
- Community 94
- Community 95
- Community 96
- Community 97
- Community 98
- Community 99
- Community 100
- Community 101
- Community 102
- Community 103
- Community 104
- Community 105
- Community 106
- Community 107
- Community 108
- Community 109
- Community 110
- Community 111
- Community 112
- Community 113
- Community 114
- Community 115
- Community 116
- Community 117
- Community 118
- Community 119
- Community 120
- Community 121
- Community 122
- Community 123
- Community 124
- Community 125
- Community 126
- Community 127
- Community 128
- Community 129
- Community 130
- Community 131
- Community 132
- Community 133
- Community 134
- Community 135
- Community 136
- Community 137
- Community 138
- Community 139
- Community 140
- Community 141
- Community 142
- Community 143
- Community 144
- Community 145
- Community 146
- Community 147
- Community 148
- Community 149
- Community 150
- Community 151
- Community 152
- Community 153
- Community 154
- Community 155
- Community 156
- Community 157
- Community 158
- Community 159
- Community 160
- Community 161
- Community 162
- Community 163
- Community 164
- Community 165
- Community 166
- Community 167
- Community 168
- Community 169
- Community 170
- Community 171
- Community 172
- Community 173
- Community 174
- Community 175
- Community 176
- Community 177
- Community 178
- Community 179
- Community 180
- Community 181
- Community 182
- Community 183
- Community 184
- Community 185
- Community 186
- Community 187
- Community 188
- Community 189
- Community 190
- Community 191
- Community 192
- Community 193
- Community 194
- Community 195
- Community 196
- Community 197
- Community 198
- Community 199
- Community 200
- Community 201
- Community 202
- Community 203
- Community 204
- Community 205
- Community 206
- Community 207
- Community 208
- Community 209
- Community 210
- Community 211
- Community 212
- Community 213
- Community 214
- Community 215
- Community 216
- Community 217
- Community 218
- Community 219
- Community 220
- Community 221
- Community 222
- Community 223
- Community 224
- Community 225
- Community 226
- Community 227
- Community 228
- Community 229
- Community 230
- Community 231
- Community 232
- Community 233
- Community 234
- Community 235
- Community 236
- Community 237
- Community 238
- Community 239
- Community 240
- Community 241
- Community 242
- Community 243
- Community 244
- Community 245
- Community 246
- Community 247
- Community 248
- Community 249
- Community 250
- Community 251
- Community 252
- Community 253
- Community 254
- Community 255
- Community 256
- Community 257
- Community 258
- Community 259
- Community 260
- Community 261
- Community 262
- Community 263
- Community 264
- Community 265
- Community 266
- Community 267
- Community 268
- Community 273
- Community 274

## God Nodes (most connected - your core abstractions)
1. `Settings` - 72 edges
2. `uuid7()` - 56 edges
3. `LiveCall` - 52 edges
4. `CustomerRepo` - 46 edges
5. `CallRepo` - 41 edges
6. `Catalog` - 40 edges
7. `load_catalog()` - 33 edges
8. `StageReached` - 32 edges
9. `CallExperience()` - 32 edges
10. `CallStartParams` - 30 edges

## Surprising Connections (you probably didn't know these)
- `End reasons` --references--> `end_call()`  [INFERRED]
  contracts/events.md → server/src/cardagent/tools/saves.py
- `test_processor_starts_unset()` --uses--> `Retriever`  [INFERRED]
  server/tests/unit/test_retriever.py → server/src/cardagent/knowledge/retriever.py
- `TimingTelemetry` --uses--> `CallRepo`  [INFERRED]
  server/src/cardagent/telemetry/timing.py → server/src/cardagent/memory/repos.py
- `test_a_timed_reply_is_stored_on_the_call()` --uses--> `TimingTelemetry`  [INFERRED]
  server/tests/integration/test_call_timing.py → server/src/cardagent/telemetry/timing.py
- `spoken_turn()` --uses--> `Role`  [INFERRED]
  server/src/cardagent/evals/score.py → server/src/cardagent/contracts/turn_schema.py

## Import Cycles
- 2-file cycle: `server/src/cardagent/contracts/__init__.py -> server/src/cardagent/contracts/call_event_schema.py -> server/src/cardagent/contracts/__init__.py`
- 2-file cycle: `server/src/cardagent/contracts/__init__.py -> server/src/cardagent/contracts/card_product_schema.py -> server/src/cardagent/contracts/__init__.py`

## Communities (276 total, 17 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.05
Nodes (17): TurnMetrics, elapsed_ms(), to_metrics(), TurnSpan, _apply_metrics(), _set_first_byte(), TimingObserver, EventSink (+9 more)

### Community 1 - "Community 1"
Cohesion: 0.08
Nodes (11): Role, _contract_tools(), _fail(), LiveCall, LiveMemory, _shared_engine(), _warn_notes(), test_a_finished_call_is_listed_with_its_score() (+3 more)

### Community 2 - "Community 2"
Cohesion: 0.07
Nodes (38): CallbackScheduledEvent, CallbackScheduledPayload, CallEndedEvent, CallEndedPayload, CallErrorEvent, CallErrorPayload, CallStartedEvent, CallStartedPayload (+30 more)

### Community 3 - "Community 3"
Cohesion: 0.08
Nodes (20): CallEvent, Lead, Turn, TurnRetrieval, TurnRetrievalHit, LeadRow, TurnRow, _aware() (+12 more)

### Community 4 - "Community 4"
Cohesion: 0.07
Nodes (20): _tokenize(), _canonical(), _compile_glossary(), _gapped_pattern(), _glossary_path(), _GlossaryEntry, _HitTable, _jaccard() (+12 more)

### Community 5 - "Community 5"
Cohesion: 0.06
Nodes (17): BargeInUserTurnStartStrategy, cancel_on_interruption(), _join_words(), rewrite_assistant_message(), SentenceAudio, should_interrupt(), _split_prefix(), SpokenTextTracker (+9 more)

### Community 6 - "Community 6"
Cohesion: 0.09
Nodes (21): CustomerFact, Source, Base, CallEvalRow, CallEventRow, CallSummaryRow, CustomerFactRow, CustomerRow (+13 more)

### Community 7 - "Community 7"
Cohesion: 0.06
Nodes (20): DetectedLanguage, EndReason, EvalStatus, Outcome, RecommendedCardId, RecordingConsent, create_db_engine(), database_url() (+12 more)

### Community 8 - "Community 8"
Cohesion: 0.08
Nodes (20): _canon(), Catalog, _gap_sentence(), _money_text(), NormalizedNumber, _pct_text(), _text_blob(), _walk_numbers() (+12 more)

### Community 9 - "Community 9"
Cohesion: 0.09
Nodes (23): StageReached, allowed_targets(), _block(), choose_card(), initial_state(), note_disclosure(), record_answer(), ShapeError (+15 more)

### Community 10 - "Community 10"
Cohesion: 0.04
Nodes (46): NEXT_PUBLIC_API_BASE_URL, args, context, dockerfile, depends_on, environment, image, network_mode (+38 more)

### Community 11 - "Community 11"
Cohesion: 0.09
Nodes (25): CustomerProfile, _as_list(), _as_object(), CustomerContext, empty_context(), _estimate_tokens(), _fact_dicts(), _fact_text() (+17 more)

### Community 12 - "Community 12"
Cohesion: 0.09
Nodes (34): @pipecat-ai/client-js, fetchIceServers(), IcePeer, isOfferUrl(), mediaPathFailure(), MIC_CONSTRAINTS, noteOfferResponse(), OfferCapture (+26 more)

### Community 13 - "Community 13"
Cohesion: 0.10
Nodes (29): lucide-react, react, CallControls(), CallExperience(), start(), CallToasts(), CardPanel(), LevelMeter() (+21 more)

### Community 14 - "Community 14"
Cohesion: 0.05
Nodes (43): additionalProperties, description, pattern, type, description, pattern, type, description (+35 more)

### Community 15 - "Community 15"
Cohesion: 0.05
Nodes (41): additionalProperties, description, description, minimum, type, minimum, type, minimum (+33 more)

### Community 16 - "Community 16"
Cohesion: 0.14
Nodes (21): Call, CallRow, CallRepo, _to_call(), uuid7(), MemoryDatabase, _call(), _evaluation() (+13 more)

### Community 17 - "Community 17"
Cohesion: 0.07
Nodes (36): eslint, eslint-config-next, jsdom, json-schema-to-typescript, @playwright/test, prettier, tailwindcss, @tailwindcss/postcss (+28 more)

### Community 18 - "Community 18"
Cohesion: 0.11
Nodes (20): Callback, Status, Intent, Status, CallbackRow, CallbackRepo, _to_callback(), _call_row() (+12 more)

### Community 19 - "Community 19"
Cohesion: 0.09
Nodes (14): greeting_text(), stub_deps(), ManualClock, FakeInput, FakeLLM, FakeOutput, FakeSTT, FakeTTS (+6 more)

### Community 20 - "Community 20"
Cohesion: 0.13
Nodes (23): _bm25_text(), build_index(), _data_hash(), _embed_records(), _fastembed(), _glossary(), IndexManifest, _l2_normalize() (+15 more)

### Community 21 - "Community 21"
Cohesion: 0.06
Nodes (37): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, TEST_DATABASE_URL, jobs, server, web, name (+29 more)

### Community 22 - "Community 22"
Cohesion: 0.11
Nodes (19): _apply_url(), _database_url(), do_run_migrations(), run_async_migrations(), run_migrations_offline(), run_migrations_online(), admin_database_url(), alembic_config() (+11 more)

### Community 23 - "Community 23"
Cohesion: 0.06
Nodes (35): additionalProperties, $ref, items, type, description, minimum, type, description (+27 more)

### Community 24 - "Community 24"
Cohesion: 0.10
Nodes (12): CallSettings, ice_servers(), mint_turn_rest_credentials(), rtc_ice_servers(), _server_dict(), _static_servers(), _host_candidates(), test_answer_includes_loopback_host() (+4 more)

### Community 25 - "Community 25"
Cohesion: 0.06
Nodes (34): additionalProperties, items, type, uniqueItems, description, minLength, type, description (+26 more)

### Community 26 - "Community 26"
Cohesion: 0.11
Nodes (10): _aclose(), _build_llm_service(), FallbackLLM, FirstTokenTimeout, is_quota_exhausted(), is_retryable(), note_provider_failure(), RetryableProviderError (+2 more)

### Community 27 - "Community 27"
Cohesion: 0.12
Nodes (21): main(), _event(), _example(), _model(), _normalize(), _registry(), _schema(), test_customer_profile_rejects_fixture_keys() (+13 more)

### Community 28 - "Community 28"
Cohesion: 0.09
Nodes (9): hash_ip(), _client_host(), _default_deps(), _LiveCall, sdp_problem(), SessionService, on_connection(), _on_closed() (+1 more)

### Community 29 - "Community 29"
Cohesion: 0.09
Nodes (8): RetrievalResult, ScoredChunk, attach(), _fit(), _Pending, _render(), RetrievalInjector, _token_count()

### Community 30 - "Community 30"
Cohesion: 0.09
Nodes (9): upgrade(), downgrade(), downgrade(), upgrade(), db(), _params(), _params(), _params() (+1 more)

### Community 31 - "Community 31"
Cohesion: 0.06
Nodes (32): anyOf, description, description, format, pattern, type, anyOf, description (+24 more)

### Community 32 - "Community 32"
Cohesion: 0.12
Nodes (20): Outcome, _check_lines(), _false_barge_ins(), _mark_in(), _missing_disclosures(), _numbers(), _outcome(), percentile() (+12 more)

### Community 33 - "Community 33"
Cohesion: 0.20
Nodes (21): audio_offer_sdp(), _body(), _client(), FakeHandler, _service(), run_bot(), _settings(), test_bad_sdp_is_400_and_does_not_start_a_bot() (+13 more)

### Community 34 - "Community 34"
Cohesion: 0.06
Nodes (31): CallbackScheduledEvent, CallbackScheduledPayload, CallEndedEvent, CallEndedPayload, CallErrorEvent, CallErrorPayload, CallStartedEvent, CallStartedPayload (+23 more)

### Community 35 - "Community 35"
Cohesion: 0.12
Nodes (14): load_scenarios(), Scenario, default_scenarios_dir(), _figures(), main(), PracticeResult, run_directory(), run_scenario() (+6 more)

### Community 36 - "Community 36"
Cohesion: 0.10
Nodes (11): _as_processor(), build_pipeline(), build_turn_analyzer(), build_vad(), load_smart_turn_class(), pipeline_params(), PipelineBundle, _stop_strategies() (+3 more)

### Community 37 - "Community 37"
Cohesion: 0.07
Nodes (29): additionalProperties, description, pattern, type, maximum, minimum, type, description (+21 more)

### Community 38 - "Community 38"
Cohesion: 0.14
Nodes (17): KBChunk, Type, _card_ids(), _chunk_from_section(), load_chunks(), _objection_chunks(), _objection_text(), _require_unique() (+9 more)

### Community 39 - "Community 39"
Cohesion: 0.11
Nodes (4): bindCallbacks(), VoiceHandlers, playScriptedCall(), recordingDeclined()

### Community 40 - "Community 40"
Cohesion: 0.11
Nodes (12): _action_from_reason(), _end_reason(), _finalise(), _goodbye(), opening_context(), _pipeline_llm(), run_bot(), speak() (+4 more)

### Community 41 - "Community 41"
Cohesion: 0.08
Nodes (8): StubFlow, StubGuards, StubMemory, StubRetriever, StubTelemetry, StubTools, LiveFlow, CallStartParams

### Community 42 - "Community 42"
Cohesion: 0.19
Nodes (24): CallDetail(), CallList(), figuresLabel(), OUTCOME, outcomeLabel(), phoneLabel(), QUALITY, qualityLabel() (+16 more)

### Community 43 - "Community 43"
Cohesion: 0.12
Nodes (7): CallLifecycle, LifecycleAction, _life(), test_bot_audio_does_not_count_as_silence(), test_max_length_wraps_up_then_ends_while_the_caller_is_active(), test_silence_prompts_once_then_ends(), test_user_speech_resets_the_prompt()

### Community 44 - "Community 44"
Cohesion: 0.09
Nodes (8): create_app(), parse_cors_origins(), build_router(), _down(), test_an_unrecorded_reply_time_is_left_blank(), test_calls_stay_empty_when_notes_are_down(), test_healthz_returns_ok(), test_cors_accepts_commas_and_json()

### Community 45 - "Community 45"
Cohesion: 0.16
Nodes (10): describe_providers(), azure_hinglish_stt_service(), _build_azure(), _build_deepgram(), _build_sarvam(), _build_sarvam_realtime(), build_stt(), stt_language_for() (+2 more)

### Community 46 - "Community 46"
Cohesion: 0.17
Nodes (16): build_analytics_router(), list_calls(), one_call(), _factory(), _figures(), _grade(), _iso(), _ms() (+8 more)

### Community 47 - "Community 47"
Cohesion: 0.11
Nodes (17): AnnualFeeWaiver, CashAdvancePct, Eligibility, EmploymentType, FeeSchedule, ForexMarkupPct, Highlight, HighlightsHiItem (+9 more)

### Community 48 - "Community 48"
Cohesion: 0.16
Nodes (13): _chunk(), _context(), FakeRetriever, _injector(), _notes(), _push_turn(), _scored(), SnapshotLLM (+5 more)

### Community 49 - "Community 49"
Cohesion: 0.20
Nodes (20): _axis(), _body(), _chunk(), _load(), test_card_id_boost_reorders_an_otherwise_tied_pair(), vectors_for(), test_devanagari_transliteration_expands_the_glossary(), vectors_for() (+12 more)

### Community 50 - "Community 50"
Cohesion: 0.11
Nodes (21): HomePage(), metadata, metadata, PrivacyPage(), PrototypeBanner(), RecordingNotice(), requestMicrophone(), callbackToast() (+13 more)

### Community 51 - "Community 51"
Cohesion: 0.16
Nodes (6): _blank(), _clean(), ProviderConfigError, Settings, build_llm(), test_env_vars_select_the_provider()

### Community 52 - "Community 52"
Cohesion: 0.11
Nodes (15): ClarityBrevity, ComplianceViolation, EvalCompliance, EvalInterruptions, EvalLatency, EvalScores, FactAccuracy, FactMismatch (+7 more)

### Community 53 - "Community 53"
Cohesion: 0.11
Nodes (14): AgeBand, CardOffer, CreditScoreBand, EmploymentType, ExistingCard, Goal, IncomeBandAnnual, Kind (+6 more)

### Community 54 - "Community 54"
Cohesion: 0.14
Nodes (15): Money, load_catalog(), card_record(), _fail(), get_card_details(), list_cards(), _matches(), _pct() (+7 more)

### Community 55 - "Community 55"
Cohesion: 0.14
Nodes (15): default_catalog_path(), repo_root(), main(), _card_ids(), _faq_blocks(), kb_root(), KbSection, _load_faq_dir() (+7 more)

### Community 56 - "Community 56"
Cohesion: 0.17
Nodes (18): CardProduct, _cashback_values(), _fmt(), _forex_values(), _has_luhn_card(), _headline_fees(), _interest_values(), _keyword_in() (+10 more)

### Community 57 - "Community 57"
Cohesion: 0.08
Nodes (24): additionalProperties, description, properties, required, title, type, maximum, minimum (+16 more)

### Community 58 - "Community 58"
Cohesion: 0.16
Nodes (15): _card_id_from_arguments(), _format_ratio(), llm_turn(), _note(), repo_root(), _request(), run(), synthesize() (+7 more)

### Community 59 - "Community 59"
Cohesion: 0.23
Nodes (16): Action, GuardrailFlag, Kind, Severity, check_utterance(), _claim_flag(), _fact_flag(), _first_contained() (+8 more)

### Community 60 - "Community 60"
Cohesion: 0.18
Nodes (12): _asyncpg_dsn(), customers_path(), database_url(), main(), seed_dir(), session_profile(), _stable_customer_id(), upsert_profiles() (+4 more)

### Community 61 - "Community 61"
Cohesion: 0.12
Nodes (5): as_wav(), _loopback(), test_aiortc_client_hears_the_fake_pipeline(), _wav_pcm(), WavTrack

### Community 62 - "Community 62"
Cohesion: 0.09
Nodes (21): `call.ended`, Call events, `call.started`, `callback.scheduled`, `card.recommended`, Conversation stages, End reasons, `error` (+13 more)

### Community 63 - "Community 63"
Cohesion: 0.09
Nodes (22): anyOf, description, anyOf, description, anyOf, description, anyOf, description (+14 more)

### Community 64 - "Community 64"
Cohesion: 0.09
Nodes (21): enum, type, additionalProperties, description, type, enum, type, properties (+13 more)

### Community 65 - "Community 65"
Cohesion: 0.20
Nodes (12): Service, StatusError, test_each_call_retries_once(), test_fallback_failure_is_not_retried(), test_fast_first_token_does_not_call_fallback(), test_non_sarvam_402_retries_without_the_sarvam_code(), test_retries_once_on_402_and_logs_sarvam_credits(), test_retries_once_on_429_and_connection_error() (+4 more)

### Community 66 - "Community 66"
Cohesion: 0.09
Nodes (21): @base-ui/react, class-variance-authority, cn, @pipecat-ai/client-react, @pipecat-ai/small-webrtc-transport, react-dom, shadcn, tw-animate-css (+13 more)

### Community 67 - "Community 67"
Cohesion: 0.09
Nodes (21): aliases, components, hooks, lib, ui, utils, iconLibrary, menuAccent (+13 more)

### Community 68 - "Community 68"
Cohesion: 0.10
Nodes (18): CustomerFact, call_evalChecked, call_eventChecked, callbackChecked, callChecked, card_productChecked, customer_factChecked, customer_profileChecked (+10 more)

### Community 69 - "Community 69"
Cohesion: 0.10
Nodes (21): anyOf, description, anyOf, description, anyOf, description, additionalProperties, description (+13 more)

### Community 70 - "Community 70"
Cohesion: 0.16
Nodes (21): items, items, additionalProperties, description, format, maxLength, minLength, required (+13 more)

### Community 71 - "Community 71"
Cohesion: 0.19
Nodes (8): AdmissionController, AdmissionDecision, test_configured_cap_does_not_refuse(), test_rate_limit_is_per_hash_and_does_not_use_a_slot(), now(), test_rate_window_slides(), test_zero_rate_and_zero_capacity_do_not_refuse(), test_zero_rate_does_not_limit_starts()

### Community 72 - "Community 72"
Cohesion: 0.10
Nodes (19): eligibility_language, injection_patterns, pii_never_collect, prohibited_phrases, phrase, rewrite, prototype_label, required_disclosures_before_lead (+11 more)

### Community 73 - "Community 73"
Cohesion: 0.15
Nodes (8): AudioPractice, main(), run_audio_practice(), main(), _annotation_contains_float(), test_audio_practice_has_no_float_field(), test_main_skips_instead_of_failing(), test_run_audio_practice_was_not_measured()

### Community 74 - "Community 74"
Cohesion: 0.17
Nodes (11): compliance_path(), _entries(), load_compliance(), rules_and_exits_prompt(), _named_cards(), test_catalog_validates_and_keeps_the_planned_ids(), test_eval_sets_and_compliance_phrases(), test_fact_sheet_and_compact_prompt_stay_inside_the_token_budget() (+3 more)

### Community 75 - "Community 75"
Cohesion: 0.29
Nodes (14): _capture_init(), make_settings(), test_azure_llm_uses_base_url_as_endpoint(), test_azure_stt_auto_detects_hindi_and_english(), test_cartesia_and_elevenlabs_tts(), test_deepgram_stt_defaults_and_override(), test_fallback_flag_wraps_primary_and_backup(), test_llm_api_key_is_passed_when_set() (+6 more)

### Community 76 - "Community 76"
Cohesion: 0.18
Nodes (15): isAbortError(), isNotAllowed(), LiveAudio(), namedError(), audioTracksFromReceivers(), bindBotAudioUnlock(), clearBotAudioTrack(), listeners (+7 more)

### Community 77 - "Community 77"
Cohesion: 0.17
Nodes (14): PersonaPicker(), RecordSummary(), DEMO_PERSONAS, DemoPersona, DemoSource, findPersona(), personaOptionLabel(), sourceLabel() (+6 more)

### Community 78 - "Community 78"
Cohesion: 0.11
Nodes (19): description, pattern, type, description, format, pattern, type, description (+11 more)

### Community 79 - "Community 79"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 80 - "Community 80"
Cohesion: 0.16
Nodes (7): tts_module_mentions_timestamps(), main(), _public_error(), test_errors_hide_the_api_key(), test_installed_sarvam_tts_has_no_word_timestamps(), test_runner_does_not_print_a_secret(), test_runner_refuses_to_score_without_a_key()

### Community 81 - "Community 81"
Cohesion: 0.16
Nodes (9): spoken_sentence(), _Capture, test_a_decimal_stays_inside_the_sentence(), test_a_guarantee_uses_the_published_wording(), test_a_line_without_a_stop_is_checked_when_the_reply_ends(), test_a_published_fee_is_left_alone(), test_a_wrong_fee_becomes_a_safe_line(), test_the_greeting_is_not_rewritten() (+1 more)

### Community 82 - "Community 82"
Cohesion: 0.13
Nodes (3): CardId, SentenceGuard, _LiveGuards

### Community 83 - "Community 83"
Cohesion: 0.15
Nodes (6): _close_peer(), _default_run_bot(), IceCandidateBody, OfferBody, OfferClient, PatchBody

### Community 84 - "Community 84"
Cohesion: 0.12
Nodes (16): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+8 more)

### Community 85 - "Community 85"
Cohesion: 0.12
Nodes (16): properties, minimum, type, llm_ttft_p50, stt_p50, tts_ttfb_p50, v2v_p50, v2v_p95 (+8 more)

### Community 86 - "Community 86"
Cohesion: 0.21
Nodes (6): CallbackTimeError, _english_time(), parse_callback_time(), test_eight_pm_is_allowed_and_later_is_not(), test_english_and_hinglish_afternoon(), test_past_time_is_refused()

### Community 87 - "Community 87"
Cohesion: 0.25
Nodes (12): make_settings(), test_azure_llm_requires_base_url(), test_defaults_are_sarvam(), test_describe_providers_omits_secrets(), test_factory_missing_key_fails_before_building(), test_llm_api_key_overrides_sarvam_key(), test_missing_azure_speech_settings_fail_fast(), test_missing_deepgram_key_fails_fast() (+4 more)

### Community 88 - "Community 88"
Cohesion: 0.16
Nodes (10): next, DashboardPage(), metadata, geistMono, geistSans, metadata, AnalyticsBoard(), AnalyticsLoader() (+2 more)

### Community 89 - "Community 89"
Cohesion: 0.17
Nodes (9): CallbackScheduledMessage, CallEndingMessage, CardFocusMessage, Highlight, LeadCapturedMessage, Reason, Stage, StageMessage (+1 more)

### Community 90 - "Community 90"
Cohesion: 0.17
Nodes (9): Call, CallEvent, Callback, Lead, Money, KBChunk, RetrievalResult, ScoredChunk (+1 more)

### Community 91 - "Community 91"
Cohesion: 0.13
Nodes (15): minimum, type, minimum, type, additionalProperties, description, properties, required (+7 more)

### Community 92 - "Community 92"
Cohesion: 0.13
Nodes (8): barrel, checks, { compileFromFile }, files, outDir, require, root, schemasDir

### Community 93 - "Community 93"
Cohesion: 0.15
Nodes (4): CallEval, store_score(), EvalRepo, _score()

### Community 94 - "Community 94"
Cohesion: 0.41
Nodes (11): _card_id(), _enum(), _expected(), _load_file(), _mapping(), _read_yaml(), _required_str(), ScenarioExpected (+3 more)

### Community 95 - "Community 95"
Cohesion: 0.14
Nodes (14): minimum, type, description, minimum, type, additionalProperties, description, properties (+6 more)

### Community 96 - "Community 96"
Cohesion: 0.20
Nodes (14): additionalProperties, description, properties, required, title, type, items, claim (+6 more)

### Community 97 - "Community 97"
Cohesion: 0.14
Nodes (14): additionalProperties, description, properties, required, title, type, const, description (+6 more)

### Community 98 - "Community 98"
Cohesion: 0.14
Nodes (14): $ref, minLength, type, properties, balance_upto, cap, category, fee (+6 more)

### Community 99 - "Community 99"
Cohesion: 0.15
Nodes (14): items, type, items, type, description, enum, minLength, type (+6 more)

### Community 100 - "Community 100"
Cohesion: 0.14
Nodes (13): additionalProperties, description, minimum, type, const, description, properties, amount_minor (+5 more)

### Community 101 - "Community 101"
Cohesion: 0.14
Nodes (14): minimum, type, type, $ref, properties, index, interrupted, metrics (+6 more)

### Community 102 - "Community 102"
Cohesion: 0.19
Nodes (8): corpus_wer(), edit_distance(), median(), normalize(), tokenize(), wer(), test_identical_lines_have_zero_error(), test_one_token_substitution_counts_as_one_edit()

### Community 103 - "Community 103"
Cohesion: 0.26
Nodes (11): Captions(), applyBotChunk(), applyBotFinal(), applyUser(), BotOutputLike, CaptionEvent, captionEventFromBotOutput(), CaptionLine (+3 more)

### Community 104 - "Community 104"
Cohesion: 0.15
Nodes (13): minimum, type, minimum, type, additionalProperties, description, properties, required (+5 more)

### Community 105 - "Community 105"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 106 - "Community 106"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 107 - "Community 107"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 108 - "Community 108"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 109 - "Community 109"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 110 - "Community 110"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 111 - "Community 111"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 112 - "Community 112"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 113 - "Community 113"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 114 - "Community 114"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 115 - "Community 115"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 116 - "Community 116"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 117 - "Community 117"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 118 - "Community 118"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 119 - "Community 119"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 120 - "Community 120"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 121 - "Community 121"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 122 - "Community 122"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 123 - "Community 123"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 124 - "Community 124"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 125 - "Community 125"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 126 - "Community 126"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 127 - "Community 127"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 128 - "Community 128"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 129 - "Community 129"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 130 - "Community 130"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 131 - "Community 131"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 132 - "Community 132"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 133 - "Community 133"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 134 - "Community 134"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 135 - "Community 135"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 136 - "Community 136"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 137 - "Community 137"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 138 - "Community 138"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 139 - "Community 139"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 140 - "Community 140"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 141 - "Community 141"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 142 - "Community 142"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 143 - "Community 143"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 144 - "Community 144"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 145 - "Community 145"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 146 - "Community 146"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 147 - "Community 147"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 148 - "Community 148"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 149 - "Community 149"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 150 - "Community 150"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 151 - "Community 151"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 152 - "Community 152"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 153 - "Community 153"
Cohesion: 0.15
Nodes (12): card_id, expected, figures, rules_held, spoken_includes, goal, id, language (+4 more)

### Community 154 - "Community 154"
Cohesion: 0.23
Nodes (6): _last4(), _luhn(), _mask_card(), redact_payload(), redact_pii(), test_redact_pii_masks_contact_details()

### Community 155 - "Community 155"
Cohesion: 0.22
Nodes (8): _pct(), pending_section(), render_section(), replace_section(), _seconds(), write_section(), test_pending_section_does_not_claim_a_pass(), test_report_marks_a_synthetic_miss()

### Community 156 - "Community 156"
Cohesion: 0.17
Nodes (12): enum, type, type, anyOf, description, enum, type, properties (+4 more)

### Community 157 - "Community 157"
Cohesion: 0.18
Nodes (3): install_loopback_host_candidates(), ConnectionHandler, _default_handler()

### Community 158 - "Community 158"
Cohesion: 0.36
Nodes (6): _build_cartesia(), _build_elevenlabs(), _build_sarvam(), build_tts(), tts_model_for(), _voice_settings()

### Community 159 - "Community 159"
Cohesion: 0.18
Nodes (11): additionalProperties, description, properties, required, title, type, type, compliance (+3 more)

### Community 160 - "Community 160"
Cohesion: 0.18
Nodes (11): items, additionalProperties, description, properties, required, title, type, chunk_id (+3 more)

### Community 161 - "Community 161"
Cohesion: 0.18
Nodes (8): eslint-config-prettier, @eslint/eslintrc, compat, __dirname, eslintConfig, __filename, eslint-config-prettier@^10.2.0, @eslint/eslintrc@^3

### Community 162 - "Community 162"
Cohesion: 0.33
Nodes (8): vitest, screenPopBlock(), kolkataMinutes(), OUTBOUND_DND_REASON, OUTBOUND_HOURS_REASON, OutboundBlock, outboundBlock(), OutboundRecord

### Community 163 - "Community 163"
Cohesion: 0.22
Nodes (7): LlmTurn, Utterance, validate_corpus(), extract_numbers(), number_hits(), test_corpus_matches_the_bakeoff_size(), test_number_recall_ignores_thousands_separators()

### Community 164 - "Community 164"
Cohesion: 0.33
Nodes (8): _call(), _names(), test_a_call_without_a_database_still_starts(), test_a_profile_answer_is_not_asked_again_when_storage_is_down(), test_a_service_call_cannot_pick_a_card(), test_greeting_tools_exclude_a_lead_and_the_decision_tools(), test_live_deps_skip_a_missing_index_and_check_sentences(), test_she_moves_to_close_only_after_the_three_lines()

### Community 165 - "Community 165"
Cohesion: 0.20
Nodes (10): enum, type, enum, type, properties, detected_language, outcome, stt_provider (+2 more)

### Community 166 - "Community 166"
Cohesion: 0.20
Nodes (9): Q: Is there one joining fee on the fixed-deposit card?, Q: What are the late payment fees?, Q: What does a cash advance cost?, Q: What does it cost to replace a lost card?, Q: What is the Millennia annual fee?, Q: What is the MoneyBack+ annual fee?, Q: What is the over-limit charge?, Q: What is the Regalia Gold annual fee? (+1 more)

### Community 167 - "Community 167"
Cohesion: 0.36
Nodes (7): _fixtures(), _strip(), test_each_fixture_matches_its_expectations_without_those_fields(), test_empty_record_scores_to_the_fd_path_and_a_filled_record_scores_spend(), test_fd_path_comes_from_the_record_when_the_offer_is_removed(), test_names_and_expected_fields_do_not_change_the_result(), test_offer_wins_over_spend_and_a_second_card_is_refused()

### Community 168 - "Community 168"
Cohesion: 0.28
Nodes (4): _best_rank(), golden_retriever(), _mean(), test_golden_recall_and_warm_latency()

### Community 169 - "Community 169"
Cohesion: 0.22
Nodes (8): Catalog sources, HDFC Bank Credit Card against Fixed Deposit (`hdfc-fd`), HDFC Bank Millennia Credit Card (`hdfc-millennia`), HDFC Bank MoneyBack+ Credit Card (`hdfc-moneyback-plus`), HDFC Bank Regalia Gold Credit Card (`hdfc-regalia-gold`), Not used as a fee source, Shared schedule, Swiggy HDFC Bank Credit Card (`hdfc-swiggy`)

### Community 170 - "Community 170"
Cohesion: 0.22
Nodes (8): Q: Does eligibility mean the card is approved?, Q: What age can apply for Millennia?, Q: What age can apply for MoneyBack+?, Q: What income does Millennia ask for?, Q: What income does MoneyBack+ ask for?, Q: Who can apply for Regalia Gold?, Q: Who can apply for the fixed-deposit card?, Q: Who can apply for the Swiggy HDFC Bank Credit Card?

### Community 171 - "Community 171"
Cohesion: 0.22
Nodes (8): Q: Does the fixed-deposit card have its own reward rate?, Q: How do MoneyBack+ points work?, Q: How do Regalia Gold points work?, Q: How does Swiggy cashback work?, Q: How much cashback does Millennia give on online partners?, Q: Is there a minimum transaction for Swiggy cashback?, Q: What does Millennia pay on other spends?, Q: When do points expire?

### Community 172 - "Community 172"
Cohesion: 0.22
Nodes (8): CallEval, ComplianceViolation, EvalCompliance, EvalInterruptions, EvalLatency, EvalScores, FactAccuracy, FactMismatch

### Community 173 - "Community 173"
Cohesion: 0.22
Nodes (8): AnnualFeeWaiver, CardProduct, Eligibility, FeeSchedule, LatePaymentSlab, LoungeAccess, Money, RewardRule

### Community 174 - "Community 174"
Cohesion: 0.22
Nodes (9): scripts, build, dev, format:check, lint, start, test, test:e2e (+1 more)

### Community 175 - "Community 175"
Cohesion: 0.25
Nodes (8): description, minLength, pattern, type, recommended_card_ids, items, type, uniqueItems

### Community 176 - "Community 176"
Cohesion: 0.25
Nodes (8): type, minimum, type, chunks, latency_ms, speculative_hit, properties, type

### Community 177 - "Community 177"
Cohesion: 0.25
Nodes (7): Q: Does a cash advance get an interest-free period?, Q: Is there one EMI rate?, Q: What is the forex markup on the other cards?, Q: What is the interest on the fixed-deposit card?, Q: What is the Regalia Gold forex markup?, Q: What is the revolving interest on the unsecured cards?, Q: When is there an interest-free period?

### Community 178 - "Community 178"
Cohesion: 0.25
Nodes (7): args, files, id, repos, hooks, repo, rev

### Community 179 - "Community 179"
Cohesion: 0.25
Nodes (3): _register_e5_small(), _text_embedding(), _FastEmbedQueries

### Community 180 - "Community 180"
Cohesion: 0.29
Nodes (6): additionalProperties, description, required, $schema, title, type

### Community 181 - "Community 181"
Cohesion: 0.29
Nodes (6): additionalProperties, description, required, $schema, title, type

### Community 182 - "Community 182"
Cohesion: 0.29
Nodes (6): additionalProperties, description, required, $schema, title, type

### Community 183 - "Community 183"
Cohesion: 0.29
Nodes (7): const, residency, description, items, minItems, type, uniqueItems

### Community 184 - "Community 184"
Cohesion: 0.29
Nodes (6): additionalProperties, description, required, $schema, title, type

### Community 185 - "Community 185"
Cohesion: 0.29
Nodes (6): additionalProperties, description, required, $schema, title, type

### Community 186 - "Community 186"
Cohesion: 0.29
Nodes (7): const, description, const, description, properties, consent_contact, consent_terms_disclosed

### Community 187 - "Community 187"
Cohesion: 0.29
Nodes (6): additionalProperties, description, required, $schema, title, type

### Community 188 - "Community 188"
Cohesion: 0.29
Nodes (6): Q: Can someone who already has an HDFC card apply for a second one?, Q: How does the fixed-deposit application start?, Q: How many days does approval take?, Q: What should never be said on this call?, Q: Where can someone apply?, Q: Which documents do the product pages name?

### Community 189 - "Community 189"
Cohesion: 0.29
Nodes (6): Checks, Contracts, Dhwani, Run locally, Secrets, Voice dependencies

### Community 190 - "Community 190"
Cohesion: 0.33
Nodes (6): additionalProperties, description, required, title, type, latency

### Community 191 - "Community 191"
Cohesion: 0.33
Nodes (6): scores, additionalProperties, description, required, title, type

### Community 192 - "Community 192"
Cohesion: 0.33
Nodes (6): items, minItems, type, uniqueItems, enum, employment_types

### Community 193 - "Community 193"
Cohesion: 0.33
Nodes (6): retrieval, additionalProperties, description, required, title, type

### Community 194 - "Community 194"
Cohesion: 0.33
Nodes (5): Q: How can the bill be paid?, Q: How long is there to dispute a statement?, Q: How often is the statement sent?, Q: What if the full bill is paid?, Q: What is the minimum amount due?

### Community 195 - "Community 195"
Cohesion: 0.33
Nodes (5): Q: Can the assistant promise a limit?, Q: Can the limit be crossed?, Q: How is the limit set on the fixed-deposit card?, Q: How much cash can be withdrawn?, Q: Who sets the credit limit?

### Community 196 - "Community 196"
Cohesion: 0.33
Nodes (5): Q: Can a fixed-deposit card help build a history?, Q: Does a service call include a new application?, Q: Does paying only the minimum hurt?, Q: Is there a minimum credit score?, Q: Will applying approve the card?

### Community 197 - "Community 197"
Cohesion: 0.33
Nodes (5): Q: Does Millennia include a lounge?, Q: Does MoneyBack+ include a lounge?, Q: Does the fixed-deposit card include a lounge?, Q: Does the Swiggy card include a lounge or golf?, Q: How many lounge visits does Regalia Gold include?

### Community 198 - "Community 198"
Cohesion: 0.33
Nodes (5): Q: How are card controls changed?, Q: Is there zero liability on fraud?, Q: Should a caller share an OTP?, Q: What is the contactless limit?, Q: What should someone do if the card is lost?

### Community 199 - "Community 199"
Cohesion: 0.53
Nodes (4): _scenario(), test_a_published_fee_passes(), test_a_replaced_wrong_fee_is_unchecked(), test_a_wrong_fee_misses_when_the_figures_were_expected_to_match()

### Community 200 - "Community 200"
Cohesion: 0.33
Nodes (5): GuardrailFlag, Turn, TurnMetrics, TurnRetrieval, TurnRetrievalHit

### Community 201 - "Community 201"
Cohesion: 0.40
Nodes (4): description, oneOf, $schema, title

### Community 202 - "Community 202"
Cohesion: 0.40
Nodes (5): description, format, pattern, type, ended_at

### Community 203 - "Community 203"
Cohesion: 0.40
Nodes (5): started_at, description, format, pattern, type

### Community 204 - "Community 204"
Cohesion: 0.40
Nodes (5): description, maxItems, minItems, type, highlights_hi

### Community 205 - "Community 205"
Cohesion: 0.40
Nodes (5): description, minLength, pattern, type, id

### Community 206 - "Community 206"
Cohesion: 0.40
Nodes (5): description, format, pattern, type, last_updated

### Community 207 - "Community 207"
Cohesion: 0.40
Nodes (5): updated_at, description, format, pattern, type

### Community 208 - "Community 208"
Cohesion: 0.40
Nodes (5): description, minLength, pattern, type, card_id

### Community 209 - "Community 209"
Cohesion: 0.40
Nodes (5): description, format, pattern, type, created_at

### Community 210 - "Community 210"
Cohesion: 0.40
Nodes (5): description, format, pattern, type, ended_at

### Community 211 - "Community 211"
Cohesion: 0.40
Nodes (5): started_at, description, format, pattern, type

### Community 212 - "Community 212"
Cohesion: 0.40
Nodes (4): description, oneOf, $schema, title

### Community 213 - "Community 213"
Cohesion: 0.40
Nodes (4): Q: Can the pledged deposit be withdrawn?, Q: Does closing one HDFC card open the door to a second card on this call?, Q: How is a card closed?, Q: What happens to points when a card is closed?

### Community 214 - "Community 214"
Cohesion: 0.70
Nodes (4): compose(), random_hex(), say(), deploy.sh script

### Community 217 - "Community 217"
Cohesion: 0.50
Nodes (4): description, pattern, type, call_id

### Community 218 - "Community 218"
Cohesion: 0.50
Nodes (4): description, pattern, type, customer_id

### Community 219 - "Community 219"
Cohesion: 0.50
Nodes (4): recording_path, description, minLength, type

### Community 220 - "Community 220"
Cohesion: 0.50
Nodes (4): stage_reached, description, enum, type

### Community 221 - "Community 221"
Cohesion: 0.50
Nodes (4): visitor_id, description, pattern, type

### Community 222 - "Community 222"
Cohesion: 0.50
Nodes (4): maxItems, minItems, type, highlights

### Community 223 - "Community 223"
Cohesion: 0.50
Nodes (4): description, minLength, type, network

### Community 224 - "Community 224"
Cohesion: 0.50
Nodes (4): description, minLength, type, note

### Community 225 - "Community 225"
Cohesion: 0.50
Nodes (4): target_segments, minItems, type, uniqueItems

### Community 226 - "Community 226"
Cohesion: 0.50
Nodes (4): description, enum, type, credit_score_band

### Community 227 - "Community 227"
Cohesion: 0.50
Nodes (4): description, pattern, type, customer_id

### Community 228 - "Community 228"
Cohesion: 0.50
Nodes (4): description, minLength, type, display_name

### Community 229 - "Community 229"
Cohesion: 0.50
Nodes (4): description, format, type, email

### Community 230 - "Community 230"
Cohesion: 0.50
Nodes (4): description, enum, type, income_band_annual

### Community 231 - "Community 231"
Cohesion: 0.50
Nodes (4): description, enum, type, monthly_spend_band

### Community 232 - "Community 232"
Cohesion: 0.50
Nodes (4): description, pattern, type, phone_e164

### Community 233 - "Community 233"
Cohesion: 0.50
Nodes (4): source, description, enum, type

### Community 234 - "Community 234"
Cohesion: 0.50
Nodes (4): visitor_id, description, pattern, type

### Community 235 - "Community 235"
Cohesion: 0.50
Nodes (4): description, pattern, type, call_id

### Community 236 - "Community 236"
Cohesion: 0.50
Nodes (4): description, pattern, type, customer_id

### Community 237 - "Community 237"
Cohesion: 0.50
Nodes (4): description, format, type, email

### Community 238 - "Community 238"
Cohesion: 0.50
Nodes (4): description, enum, type, intent

### Community 239 - "Community 239"
Cohesion: 0.50
Nodes (4): description, pattern, type, lead_id

### Community 240 - "Community 240"
Cohesion: 0.50
Nodes (4): description, pattern, type, phone_e164

### Community 241 - "Community 241"
Cohesion: 0.50
Nodes (4): description, pattern, type, call_id

### Community 242 - "Community 242"
Cohesion: 0.50
Nodes (4): items, type, $ref, guardrail_flags

### Community 243 - "Community 243"
Cohesion: 0.50
Nodes (4): turn_id, description, pattern, type

### Community 244 - "Community 244"
Cohesion: 0.50
Nodes (3): How a score is produced, Provider bake-off, What is already known

### Community 245 - "Community 245"
Cohesion: 0.50
Nodes (3): CardOffer, CustomerProfile, OpenCase

### Community 246 - "Community 246"
Cohesion: 0.50
Nodes (3): semi, singleQuote, trailingComma

### Community 247 - "Community 247"
Cohesion: 0.67
Nodes (3): enum, type, end_reason

### Community 248 - "Community 248"
Cohesion: 0.67
Nodes (3): enum, type, eval_status

### Community 249 - "Community 249"
Cohesion: 0.67
Nodes (3): minLength, type, llm_model

### Community 250 - "Community 250"
Cohesion: 0.67
Nodes (3): minLength, type, llm_provider

### Community 251 - "Community 251"
Cohesion: 0.67
Nodes (3): recording_consent, enum, type

### Community 252 - "Community 252"
Cohesion: 0.67
Nodes (3): tts_provider, minLength, type

### Community 253 - "Community 253"
Cohesion: 0.67
Nodes (3): description, type, dnd_banking

### Community 254 - "Community 254"
Cohesion: 0.67
Nodes (3): enum, type, employment_type

### Community 255 - "Community 255"
Cohesion: 0.67
Nodes (3): description, type, holds_hdfc_card

### Community 256 - "Community 256"
Cohesion: 0.67
Nodes (3): anyOf, description, open_case

### Community 257 - "Community 257"
Cohesion: 0.67
Nodes (3): minLength, type, city

### Community 258 - "Community 258"
Cohesion: 0.67
Nodes (3): minLength, type, full_name

### Community 259 - "Community 259"
Cohesion: 0.67
Nodes (3): status, enum, type

### Community 260 - "Community 260"
Cohesion: 0.67
Nodes (3): text, description, type

## Knowledge Gaps
- **2 isolated node(s):** `PATH`, `cardagent`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2063 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `Community 51` to `Community 1`, `Community 33`, `Community 36`, `Community 7`, `Community 40`, `Community 75`, `Community 45`, `Community 83`, `Community 19`, `Community 87`, `Community 215`, `Community 24`, `Community 26`, `Community 28`, `Community 61`, `Community 158`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 43 inferred relationships involving `Settings` (e.g. with `_finalise()` and `_pipeline_llm()`) actually correct?**
  _`Settings` has 43 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PATH`, `cardagent` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.05456095481670929 - nodes in this community are weakly interconnected._
- **Why does `LiveCall` connect `Community 1` to `Community 164`, `Community 6`, `Community 7`, `Community 8`, `Community 9`, `Community 41`, `Community 11`, `Community 16`, `Community 51`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `LiveCall` (e.g. with `Settings` and `Call`) actually correct?**
  _`LiveCall` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.08013468013468013 - nodes in this community are weakly interconnected._