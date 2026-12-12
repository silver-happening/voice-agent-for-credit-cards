# Graph Report - voice-agent-for-credit-cards  (2026-12-12)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 2375 nodes · 3924 edges · 181 communities (166 shown, 15 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 168 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0de7fbd8`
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
- Community 179
- Community 180

## God Nodes (most connected - your core abstractions)
1. `Settings` - 63 edges
2. `CallExperience()` - 30 edges
3. `Catalog` - 27 edges
4. `run_bot()` - 24 edges
5. `CallSettings` - 21 edges
6. `SessionService` - 21 edges
7. `load_catalog()` - 21 edges
8. `build_pipeline()` - 21 edges
9. `bindCallbacks()` - 21 edges
10. `uuid7()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `_finalise()` --uses--> `Settings`  [INFERRED]
  server/src/cardagent/pipeline/bot.py → server/src/cardagent/config.py
- `_pipeline_llm()` --uses--> `Settings`  [INFERRED]
  server/src/cardagent/pipeline/bot.py → server/src/cardagent/config.py
- `run_bot()` --uses--> `Settings`  [INFERRED]
  server/src/cardagent/pipeline/bot.py → server/src/cardagent/config.py
- `build_pipeline()` --uses--> `Settings`  [INFERRED]
  server/src/cardagent/pipeline/builder.py → server/src/cardagent/config.py
- `build_turn_analyzer()` --uses--> `Settings`  [INFERRED]
  server/src/cardagent/pipeline/builder.py → server/src/cardagent/config.py

## Import Cycles
- 2-file cycle: `server/src/cardagent/contracts/__init__.py -> server/src/cardagent/contracts/call_event_schema.py -> server/src/cardagent/contracts/__init__.py`
- 2-file cycle: `server/src/cardagent/contracts/__init__.py -> server/src/cardagent/contracts/card_product_schema.py -> server/src/cardagent/contracts/__init__.py`

## Communities (181 total, 15 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.05
Nodes (50): main(), CustomerProfile, repo_root(), _card_ids(), _faq_blocks(), kb_root(), KbSection, _load_faq_dir() (+42 more)

### Community 1 - "Community 1"
Cohesion: 0.06
Nodes (34): _blank(), _clean(), ProviderConfigError, Settings, describe_providers(), build_llm(), azure_hinglish_stt_service(), _build_azure() (+26 more)

### Community 2 - "Community 2"
Cohesion: 0.07
Nodes (22): _aclose(), _build_llm_service(), FallbackLLM, FirstTokenTimeout, is_quota_exhausted(), is_retryable(), note_provider_failure(), RetryableProviderError (+14 more)

### Community 3 - "Community 3"
Cohesion: 0.07
Nodes (39): CallbackScheduledEvent, CallbackScheduledPayload, CallEndedEvent, CallEndedPayload, CallErrorEvent, CallErrorPayload, CallEvent, CallStartedEvent (+31 more)

### Community 4 - "Community 4"
Cohesion: 0.05
Nodes (43): additionalProperties, description, pattern, type, description, pattern, type, description (+35 more)

### Community 5 - "Community 5"
Cohesion: 0.05
Nodes (41): additionalProperties, description, description, minimum, type, minimum, type, minimum (+33 more)

### Community 6 - "Community 6"
Cohesion: 0.06
Nodes (40): minimum, type, minimum, type, additionalProperties, description, properties, required (+32 more)

### Community 7 - "Community 7"
Cohesion: 0.09
Nodes (15): _action_from_reason(), _end_reason(), _goodbye(), _pipeline_llm(), run_bot(), _on_connected(), speak(), greeting_text() (+7 more)

### Community 8 - "Community 8"
Cohesion: 0.05
Nodes (37): additionalProperties, description, properties, required, title, type, items, minItems (+29 more)

### Community 9 - "Community 9"
Cohesion: 0.11
Nodes (25): CallControls(), CallExperience(), start(), screenPopBlock(), CallToasts(), Captions(), CardPanel(), LevelMeter() (+17 more)

### Community 10 - "Community 10"
Cohesion: 0.06
Nodes (35): additionalProperties, $ref, items, type, description, minimum, type, description (+27 more)

### Community 11 - "Community 11"
Cohesion: 0.09
Nodes (25): next, HomePage(), metadata, DashboardPage(), geistMono, geistSans, metadata, metadata (+17 more)

### Community 12 - "Community 12"
Cohesion: 0.06
Nodes (34): additionalProperties, items, type, uniqueItems, description, minLength, type, description (+26 more)

### Community 13 - "Community 13"
Cohesion: 0.13
Nodes (25): @pipecat-ai/client-js, watchPeerAudio(), fetchIceServers(), isOfferUrl(), MIC_CONSTRAINTS, noteOfferResponse(), OfferCapture, postClientMetric() (+17 more)

### Community 14 - "Community 14"
Cohesion: 0.09
Nodes (12): _as_processor(), build_pipeline(), build_turn_analyzer(), build_vad(), load_smart_turn_class(), pipeline_params(), PipelineBundle, _stop_strategies() (+4 more)

### Community 15 - "Community 15"
Cohesion: 0.09
Nodes (10): GuardrailFlag, CardId, KBChunk, Type, Money, RetrievalResult, ScoredChunk, TurnMetrics (+2 more)

### Community 16 - "Community 16"
Cohesion: 0.06
Nodes (31): CallbackScheduledEvent, CallbackScheduledPayload, CallEndedEvent, CallEndedPayload, CallErrorEvent, CallErrorPayload, CallStartedEvent, CallStartedPayload (+23 more)

### Community 17 - "Community 17"
Cohesion: 0.07
Nodes (29): additionalProperties, description, pattern, type, maximum, minimum, type, description (+21 more)

### Community 18 - "Community 18"
Cohesion: 0.12
Nodes (10): system_prompt(), FakeInput, FakeLLM, FakeOutput, FakeSTT, FakeTTS, _settings(), test_pipeline_order_and_prompt() (+2 more)

### Community 19 - "Community 19"
Cohesion: 0.11
Nodes (5): clearBotAudioTrack(), bindCallbacks(), VoiceHandlers, playScriptedCall(), recordingDeclined()

### Community 20 - "Community 20"
Cohesion: 0.12
Nodes (12): Call, DetectedLanguage, EndReason, EvalStatus, Outcome, RecommendedCardId, RecordingConsent, StageReached (+4 more)

### Community 21 - "Community 21"
Cohesion: 0.17
Nodes (16): uuid7(), audio_offer_sdp(), _body(), _client(), FakeConnection, FakeHandler, _service(), _settings() (+8 more)

### Community 22 - "Community 22"
Cohesion: 0.11
Nodes (17): AnnualFeeWaiver, CashAdvancePct, Eligibility, EmploymentType, FeeSchedule, ForexMarkupPct, Highlight, HighlightsHiItem (+9 more)

### Community 23 - "Community 23"
Cohesion: 0.10
Nodes (9): cancel_on_interruption(), _join_words(), rewrite_assistant_message(), SentenceAudio, _split_prefix(), SpokenTextTracker, truncate_spoken(), test_side_effect_tools_are_kept() (+1 more)

### Community 24 - "Community 24"
Cohesion: 0.09
Nodes (26): jobs, server, web, name, on, pull_request, push, branches (+18 more)

### Community 25 - "Community 25"
Cohesion: 0.10
Nodes (25): @base-ui/react, class-variance-authority, cn, lucide-react, @pipecat-ai/client-react, @pipecat-ai/small-webrtc-transport, react-dom, shadcn (+17 more)

### Community 26 - "Community 26"
Cohesion: 0.10
Nodes (5): as_wav(), _loopback(), test_aiortc_client_hears_the_fake_pipeline(), _wav_pcm(), WavTrack

### Community 27 - "Community 27"
Cohesion: 0.15
Nodes (14): _card_id_from_arguments(), _format_ratio(), llm_turn(), main(), _note(), repo_root(), _request(), run() (+6 more)

### Community 28 - "Community 28"
Cohesion: 0.11
Nodes (14): AgeBand, CardOffer, CreditScoreBand, EmploymentType, ExistingCard, Goal, IncomeBandAnnual, Kind (+6 more)

### Community 29 - "Community 29"
Cohesion: 0.08
Nodes (25): anyOf, description, anyOf, description, anyOf, description, minItems, type (+17 more)

### Community 30 - "Community 30"
Cohesion: 0.12
Nodes (6): BargeInUserTurnStartStrategy, should_interrupt(), transcript_confidence(), test_backchannel_does_not_interrupt(), test_echo_window_ignores_vad_unless_confidence_is_high(), test_two_words_or_long_vad_interrupt()

### Community 31 - "Community 31"
Cohesion: 0.12
Nodes (12): CallEval, ComplianceViolation, EvalCompliance, EvalInterruptions, EvalLatency, EvalScores, FactAccuracy, FactMismatch (+4 more)

### Community 32 - "Community 32"
Cohesion: 0.15
Nodes (17): react, isAbortError(), isNotAllowed(), LiveAudio(), namedError(), Button(), buttonVariants, audioTracksFromReceivers() (+9 more)

### Community 33 - "Community 33"
Cohesion: 0.09
Nodes (21): enum, type, additionalProperties, description, type, enum, type, properties (+13 more)

### Community 34 - "Community 34"
Cohesion: 0.09
Nodes (22): eslint, eslint-config-next, jsdom, prettier, tailwindcss, @tailwindcss/postcss, @types/node, @types/react (+14 more)

### Community 35 - "Community 35"
Cohesion: 0.13
Nodes (7): _canon(), Catalog, extract_spoken_numbers(), _gap_sentence(), NormalizedNumber, _walk_numbers(), test_highlights_use_only_catalog_numbers()

### Community 36 - "Community 36"
Cohesion: 0.14
Nodes (10): AdmissionController, AdmissionDecision, hash_ip(), is_uuid7(), test_capacity_refuses_without_queueing(), test_ip_hash_hides_the_address(), test_rate_limit_is_per_hash_and_does_not_use_a_slot(), now() (+2 more)

### Community 37 - "Community 37"
Cohesion: 0.09
Nodes (21): aliases, components, hooks, lib, ui, utils, iconLibrary, menuAccent (+13 more)

### Community 38 - "Community 38"
Cohesion: 0.10
Nodes (18): CustomerFact, call_evalChecked, call_eventChecked, callbackChecked, callChecked, card_productChecked, customer_factChecked, customer_profileChecked (+10 more)

### Community 39 - "Community 39"
Cohesion: 0.11
Nodes (5): create_app(), parse_cors_origins(), build_router(), test_healthz_returns_ok(), test_cors_accepts_commas_and_json()

### Community 40 - "Community 40"
Cohesion: 0.10
Nodes (21): anyOf, description, anyOf, description, anyOf, description, additionalProperties, description (+13 more)

### Community 41 - "Community 41"
Cohesion: 0.21
Nodes (12): _existing_cards(), _fit_reasons(), _from_offer(), _held_card_id(), _match_tokens(), _needs_fd(), _outcome_for_new_card(), recommend() (+4 more)

### Community 42 - "Community 42"
Cohesion: 0.29
Nodes (14): _capture_init(), make_settings(), test_azure_llm_uses_base_url_as_endpoint(), test_azure_stt_auto_detects_hindi_and_english(), test_cartesia_and_elevenlabs_tts(), test_deepgram_stt_defaults_and_override(), test_fallback_flag_wraps_primary_and_backup(), test_llm_api_key_is_passed_when_set() (+6 more)

### Community 43 - "Community 43"
Cohesion: 0.13
Nodes (6): IceCandidateBody, _LiveCall, OfferBody, OfferClient, PatchBody, sdp_problem()

### Community 44 - "Community 44"
Cohesion: 0.11
Nodes (12): json-schema-to-typescript, @vitejs/plugin-react, barrel, checks, { compileFromFile }, files, outDir, require (+4 more)

### Community 45 - "Community 45"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 46 - "Community 46"
Cohesion: 0.15
Nodes (3): CallSettings, rtc_ice_servers(), _default_handler()

### Community 47 - "Community 47"
Cohesion: 0.16
Nodes (10): corpus_number_recall(), corpus_wer(), edit_distance(), meets_stt_gate(), normalize(), tokenize(), wer(), test_identical_lines_have_zero_error() (+2 more)

### Community 48 - "Community 48"
Cohesion: 0.12
Nodes (16): additionalProperties, description, pattern, type, description, type, enum, type (+8 more)

### Community 49 - "Community 49"
Cohesion: 0.12
Nodes (16): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+8 more)

### Community 50 - "Community 50"
Cohesion: 0.23
Nodes (7): ice_servers(), mint_turn_rest_credentials(), _server_dict(), _static_servers(), test_default_ice_list_includes_stun(), test_static_turn_username_is_kept(), test_turn_rest_secret_is_not_the_password()

### Community 51 - "Community 51"
Cohesion: 0.12
Nodes (16): properties, minimum, type, llm_ttft_p50, stt_p50, tts_ttfb_p50, v2v_p50, v2v_p95 (+8 more)

### Community 52 - "Community 52"
Cohesion: 0.21
Nodes (4): _client_host(), SessionService, on_connection(), _on_closed()

### Community 53 - "Community 53"
Cohesion: 0.17
Nodes (9): CallbackScheduledMessage, CallEndingMessage, CardFocusMessage, Highlight, LeadCapturedMessage, Reason, Stage, StageMessage (+1 more)

### Community 54 - "Community 54"
Cohesion: 0.17
Nodes (9): Call, CallEvent, Callback, Lead, Money, KBChunk, RetrievalResult, ScoredChunk (+1 more)

### Community 55 - "Community 55"
Cohesion: 0.19
Nodes (6): tts_module_mentions_timestamps(), _public_error(), test_errors_hide_the_api_key(), test_installed_sarvam_tts_has_no_word_timestamps(), test_runner_does_not_print_a_secret(), test_runner_refuses_to_score_without_a_key()

### Community 56 - "Community 56"
Cohesion: 0.26
Nodes (15): items, items, additionalProperties, description, format, maxLength, minLength, required (+7 more)

### Community 57 - "Community 57"
Cohesion: 0.13
Nodes (4): StubGuards, StubRetriever, StubTelemetry, StubTools

### Community 58 - "Community 58"
Cohesion: 0.14
Nodes (14): minimum, type, description, minimum, type, additionalProperties, description, properties (+6 more)

### Community 59 - "Community 59"
Cohesion: 0.14
Nodes (14): additionalProperties, description, properties, required, title, type, const, description (+6 more)

### Community 60 - "Community 60"
Cohesion: 0.14
Nodes (14): $ref, minLength, type, properties, balance_upto, cap, category, fee (+6 more)

### Community 61 - "Community 61"
Cohesion: 0.15
Nodes (14): items, type, items, type, description, enum, minLength, type (+6 more)

### Community 62 - "Community 62"
Cohesion: 0.14
Nodes (13): additionalProperties, description, minimum, type, const, description, properties, amount_minor (+5 more)

### Community 63 - "Community 63"
Cohesion: 0.14
Nodes (14): minimum, type, type, $ref, properties, index, interrupted, metrics (+6 more)

### Community 64 - "Community 64"
Cohesion: 0.14
Nodes (13): eligibility_language, injection_patterns, pii_never_collect, prohibited_phrases, phrase, rewrite, prototype_label, required_disclosures_before_lead (+5 more)

### Community 65 - "Community 65"
Cohesion: 0.15
Nodes (13): anyOf, description, anyOf, description, needs_discovery, objection_handling, scores, additionalProperties (+5 more)

### Community 66 - "Community 66"
Cohesion: 0.15
Nodes (13): minimum, type, minimum, type, additionalProperties, description, properties, required (+5 more)

### Community 67 - "Community 67"
Cohesion: 0.22
Nodes (8): _pct(), pending_section(), render_section(), replace_section(), _seconds(), write_section(), test_pending_section_does_not_claim_a_pass(), test_report_marks_a_synthetic_miss()

### Community 68 - "Community 68"
Cohesion: 0.19
Nodes (4): CardProduct, _money_text(), _pct_text(), _text_blob()

### Community 69 - "Community 69"
Cohesion: 0.31
Nodes (9): default_catalog_path(), load_catalog(), _fixtures(), _strip(), test_each_fixture_matches_its_expectations_without_those_fields(), test_empty_record_scores_to_the_fd_path_and_a_filled_record_scores_spend(), test_fd_path_comes_from_the_record_when_the_offer_is_removed(), test_names_and_expected_fields_do_not_change_the_result() (+1 more)

### Community 70 - "Community 70"
Cohesion: 0.29
Nodes (10): applyBotChunk(), applyBotFinal(), applyUser(), BotOutputLike, CaptionEvent, captionEventFromBotOutput(), CaptionLine, mergeBotChunk() (+2 more)

### Community 71 - "Community 71"
Cohesion: 0.20
Nodes (5): Callback, Status, Action, Kind, Severity

### Community 72 - "Community 72"
Cohesion: 0.18
Nodes (11): type, type, description, type, anyOf, description, properties, consent_data_storage (+3 more)

### Community 73 - "Community 73"
Cohesion: 0.18
Nodes (11): items, additionalProperties, description, properties, required, title, type, chunk_id (+3 more)

### Community 74 - "Community 74"
Cohesion: 0.18
Nodes (8): eslint-config-prettier, @eslint/eslintrc, compat, __dirname, eslintConfig, __filename, eslint-config-prettier@^10.2.0, @eslint/eslintrc@^3

### Community 75 - "Community 75"
Cohesion: 0.22
Nodes (7): LlmTurn, Utterance, validate_corpus(), extract_numbers(), number_hits(), test_corpus_matches_the_bakeoff_size(), test_number_recall_ignores_thousands_separators()

### Community 76 - "Community 76"
Cohesion: 0.22
Nodes (3): StubFlow, StubMemory, CallStartParams

### Community 77 - "Community 77"
Cohesion: 0.33
Nodes (8): PersonaPicker(), RecordSummary(), DEMO_PERSONAS, DemoPersona, DemoSource, findPersona(), personaOptionLabel(), sourceLabel()

### Community 78 - "Community 78"
Cohesion: 0.20
Nodes (10): enum, type, enum, type, properties, detected_language, outcome, stt_provider (+2 more)

### Community 79 - "Community 79"
Cohesion: 0.38
Nodes (7): vitest, kolkataMinutes(), OUTBOUND_DND_REASON, OUTBOUND_HOURS_REASON, OutboundBlock, outboundBlock(), OutboundRecord

### Community 80 - "Community 80"
Cohesion: 0.25
Nodes (3): ConnectionHandler, _default_deps(), _default_run_bot()

### Community 81 - "Community 81"
Cohesion: 0.25
Nodes (3): Intent, Lead, Status

### Community 82 - "Community 82"
Cohesion: 0.22
Nodes (8): CallEval, ComplianceViolation, EvalCompliance, EvalInterruptions, EvalLatency, EvalScores, FactAccuracy, FactMismatch

### Community 83 - "Community 83"
Cohesion: 0.22
Nodes (8): AnnualFeeWaiver, CardProduct, Eligibility, FeeSchedule, LatePaymentSlab, LoungeAccess, Money, RewardRule

### Community 84 - "Community 84"
Cohesion: 0.36
Nodes (6): readServerMessage(), SERVER_TYPES, unwrap(), readOrCreateVisitorId(), uuidv7(), ALLOWED

### Community 85 - "Community 85"
Cohesion: 0.22
Nodes (9): scripts, build, dev, format:check, lint, start, test, test:e2e (+1 more)

### Community 86 - "Community 86"
Cohesion: 0.25
Nodes (8): description, minLength, pattern, type, recommended_card_ids, items, type, uniqueItems

### Community 87 - "Community 87"
Cohesion: 0.25
Nodes (8): type, minimum, type, chunks, latency_ms, speculative_hit, properties, type

### Community 88 - "Community 88"
Cohesion: 0.25
Nodes (7): args, files, id, repos, hooks, repo, rev

### Community 89 - "Community 89"
Cohesion: 0.29
Nodes (6): additionalProperties, description, required, $schema, title, type

### Community 90 - "Community 90"
Cohesion: 0.29
Nodes (6): additionalProperties, description, required, $schema, title, type

### Community 91 - "Community 91"
Cohesion: 0.29
Nodes (6): additionalProperties, description, required, $schema, title, type

### Community 92 - "Community 92"
Cohesion: 0.29
Nodes (6): additionalProperties, description, required, $schema, title, type

### Community 93 - "Community 93"
Cohesion: 0.29
Nodes (7): const, description, const, description, properties, consent_contact, consent_terms_disclosed

### Community 94 - "Community 94"
Cohesion: 0.29
Nodes (6): additionalProperties, description, required, $schema, title, type

### Community 95 - "Community 95"
Cohesion: 0.33
Nodes (6): additionalProperties, description, required, title, type, latency

### Community 96 - "Community 96"
Cohesion: 0.33
Nodes (6): retrieval, additionalProperties, description, required, title, type

### Community 99 - "Community 99"
Cohesion: 0.33
Nodes (5): GuardrailFlag, Turn, TurnMetrics, TurnRetrieval, TurnRetrievalHit

### Community 100 - "Community 100"
Cohesion: 0.40
Nodes (5): description, format, pattern, type, created_at

### Community 101 - "Community 101"
Cohesion: 0.40
Nodes (4): description, oneOf, $schema, title

### Community 102 - "Community 102"
Cohesion: 0.40
Nodes (5): description, format, pattern, type, ended_at

### Community 103 - "Community 103"
Cohesion: 0.40
Nodes (5): started_at, description, format, pattern, type

### Community 104 - "Community 104"
Cohesion: 0.40
Nodes (5): description, format, pattern, type, as_of

### Community 105 - "Community 105"
Cohesion: 0.40
Nodes (5): description, maxItems, minItems, type, highlights_hi

### Community 106 - "Community 106"
Cohesion: 0.40
Nodes (5): description, minLength, pattern, type, id

### Community 107 - "Community 107"
Cohesion: 0.40
Nodes (5): description, format, pattern, type, last_updated

### Community 108 - "Community 108"
Cohesion: 0.40
Nodes (5): updated_at, description, format, pattern, type

### Community 109 - "Community 109"
Cohesion: 0.40
Nodes (5): description, minLength, pattern, type, card_id

### Community 110 - "Community 110"
Cohesion: 0.40
Nodes (5): description, format, pattern, type, created_at

### Community 111 - "Community 111"
Cohesion: 0.40
Nodes (5): description, format, pattern, type, ended_at

### Community 112 - "Community 112"
Cohesion: 0.40
Nodes (5): started_at, description, format, pattern, type

### Community 113 - "Community 113"
Cohesion: 0.40
Nodes (4): description, oneOf, $schema, title

### Community 114 - "Community 114"
Cohesion: 0.40
Nodes (4): @testing-library/jest-dom, @testing-library/react, @testing-library/jest-dom@^8.0.0, @testing-library/react@^16.3.3

### Community 116 - "Community 116"
Cohesion: 0.50
Nodes (4): maximum, minimum, type, clarity_brevity

### Community 117 - "Community 117"
Cohesion: 0.50
Nodes (4): description, pattern, type, evaluator_version

### Community 118 - "Community 118"
Cohesion: 0.50
Nodes (4): maximum, minimum, type, goal_progress

### Community 119 - "Community 119"
Cohesion: 0.50
Nodes (4): maximum, minimum, type, language_match

### Community 120 - "Community 120"
Cohesion: 0.50
Nodes (4): recommendation_fit, maximum, minimum, type

### Community 121 - "Community 121"
Cohesion: 0.50
Nodes (4): tone_empathy, maximum, minimum, type

### Community 122 - "Community 122"
Cohesion: 0.50
Nodes (4): description, pattern, type, call_id

### Community 123 - "Community 123"
Cohesion: 0.50
Nodes (4): description, pattern, type, customer_id

### Community 124 - "Community 124"
Cohesion: 0.50
Nodes (4): recording_path, description, minLength, type

### Community 125 - "Community 125"
Cohesion: 0.50
Nodes (4): stage_reached, description, enum, type

### Community 126 - "Community 126"
Cohesion: 0.50
Nodes (4): visitor_id, description, pattern, type

### Community 127 - "Community 127"
Cohesion: 0.50
Nodes (4): maxItems, minItems, type, highlights

### Community 128 - "Community 128"
Cohesion: 0.50
Nodes (4): description, minLength, type, network

### Community 129 - "Community 129"
Cohesion: 0.50
Nodes (4): target_segments, minItems, type, uniqueItems

### Community 130 - "Community 130"
Cohesion: 0.50
Nodes (4): description, enum, type, credit_score_band

### Community 131 - "Community 131"
Cohesion: 0.50
Nodes (4): description, pattern, type, customer_id

### Community 132 - "Community 132"
Cohesion: 0.50
Nodes (4): description, minLength, type, display_name

### Community 133 - "Community 133"
Cohesion: 0.50
Nodes (4): description, format, type, email

### Community 134 - "Community 134"
Cohesion: 0.50
Nodes (4): description, enum, type, income_band_annual

### Community 135 - "Community 135"
Cohesion: 0.50
Nodes (4): description, enum, type, monthly_spend_band

### Community 136 - "Community 136"
Cohesion: 0.50
Nodes (4): description, pattern, type, phone_e164

### Community 137 - "Community 137"
Cohesion: 0.50
Nodes (4): source, description, enum, type

### Community 138 - "Community 138"
Cohesion: 0.50
Nodes (4): visitor_id, description, pattern, type

### Community 139 - "Community 139"
Cohesion: 0.50
Nodes (4): description, pattern, type, call_id

### Community 140 - "Community 140"
Cohesion: 0.50
Nodes (4): description, pattern, type, customer_id

### Community 141 - "Community 141"
Cohesion: 0.50
Nodes (4): description, format, type, email

### Community 142 - "Community 142"
Cohesion: 0.50
Nodes (4): description, enum, type, intent

### Community 143 - "Community 143"
Cohesion: 0.50
Nodes (4): description, pattern, type, lead_id

### Community 144 - "Community 144"
Cohesion: 0.50
Nodes (4): description, pattern, type, phone_e164

### Community 145 - "Community 145"
Cohesion: 0.50
Nodes (4): description, pattern, type, call_id

### Community 146 - "Community 146"
Cohesion: 0.50
Nodes (4): items, type, $ref, guardrail_flags

### Community 147 - "Community 147"
Cohesion: 0.50
Nodes (4): turn_id, description, pattern, type

### Community 149 - "Community 149"
Cohesion: 0.50
Nodes (3): CardOffer, CustomerProfile, OpenCase

### Community 150 - "Community 150"
Cohesion: 0.50
Nodes (3): semi, singleQuote, trailingComma

### Community 151 - "Community 151"
Cohesion: 0.67
Nodes (3): enum, type, end_reason

### Community 152 - "Community 152"
Cohesion: 0.67
Nodes (3): enum, type, eval_status

### Community 153 - "Community 153"
Cohesion: 0.67
Nodes (3): minLength, type, llm_model

### Community 154 - "Community 154"
Cohesion: 0.67
Nodes (3): minLength, type, llm_provider

### Community 155 - "Community 155"
Cohesion: 0.67
Nodes (3): recording_consent, enum, type

### Community 156 - "Community 156"
Cohesion: 0.67
Nodes (3): tts_provider, minLength, type

### Community 157 - "Community 157"
Cohesion: 0.67
Nodes (3): anyOf, description, interest_rate_monthly_pct

### Community 158 - "Community 158"
Cohesion: 0.67
Nodes (3): anyOf, description, joining_fee

### Community 159 - "Community 159"
Cohesion: 0.67
Nodes (3): minLength, type, name

### Community 160 - "Community 160"
Cohesion: 0.67
Nodes (3): source_urls, minItems, type

### Community 161 - "Community 161"
Cohesion: 0.67
Nodes (3): enum, type, age_band

### Community 162 - "Community 162"
Cohesion: 0.67
Nodes (3): description, type, dnd_banking

### Community 163 - "Community 163"
Cohesion: 0.67
Nodes (3): enum, type, employment_type

### Community 164 - "Community 164"
Cohesion: 0.67
Nodes (3): anyOf, description, offer

### Community 165 - "Community 165"
Cohesion: 0.67
Nodes (3): enum, type, preferred_language

### Community 166 - "Community 166"
Cohesion: 0.67
Nodes (3): minLength, type, city

### Community 167 - "Community 167"
Cohesion: 0.67
Nodes (3): minLength, type, full_name

### Community 168 - "Community 168"
Cohesion: 0.67
Nodes (3): status, enum, type

### Community 169 - "Community 169"
Cohesion: 0.67
Nodes (3): text, description, type

## Knowledge Gaps
- **2 isolated node(s):** `PATH`, `cardagent`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1131 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `Community 1` to `Community 2`, `Community 7`, `Community 42`, `Community 43`, `Community 14`, `Community 46`, `Community 80`, `Community 18`, `Community 20`, `Community 52`, `Community 21`, `Community 26`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Are the 37 inferred relationships involving `Settings` (e.g. with `_finalise()` and `_pipeline_llm()`) actually correct?**
  _`Settings` has 37 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PATH`, `cardagent` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.05322128851540616 - nodes in this community are weakly interconnected._
- **Why does `CallSettings` connect `Community 46` to `Community 1`, `Community 43`, `Community 50`, `Community 52`, `Community 21`, `Community 26`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Catalog` (e.g. with `CardProduct` and `system_prompt()`) actually correct?**
  _`Catalog` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.06293285155073773 - nodes in this community are weakly interconnected._