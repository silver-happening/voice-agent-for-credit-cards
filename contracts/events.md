# Call events

`CallEvent.type` is one of the names in this catalog. Each event also has `event_id` (UUIDv7), `call_id` (UUIDv7), and `ts` (UTC ISO-8601, `Z` suffix). `payload` is the object listed for that type.

These are the only `type` values `contracts/schemas/call-event.schema.json` accepts. The voice pipeline emits them. This file does not implement handlers.

Fixture keys (`blurb`, `asked_live`, `expected_outcome`, `expected_top_card_id`) are not event fields.

## Types

### `call.started`

The call connected.

| Field | Required | Notes |
|---|---|---|
| `visitor_id` | yes | Browser visitor, UUIDv7 |
| `customer_id` | no | Loaded customer, when there is one |

### `call.ended`

The call finished.

| Field | Required | Notes |
|---|---|---|
| `end_reason` | yes | `user_hangup`, `agent_end`, `timeout`, `error`, `idle` |
| `outcome` | no | See outcomes below |

### `turn.user_final`

Final user transcript for one turn.

| Field | Required | Notes |
|---|---|---|
| `index` | yes | Turn index, from 0 |
| `text` | yes | Final transcript |

### `turn.assistant_started`

The assistant started a turn.

| Field | Required | Notes |
|---|---|---|
| `index` | yes | Turn index, from 0 |

### `turn.assistant_completed`

The assistant finished a turn.

| Field | Required | Notes |
|---|---|---|
| `index` | yes | Turn index, from 0 |
| `text` | yes | Generated text |
| `spoken_text` | no | Prefix that was actually played |

### `turn.interrupted`

The caller barged in. `spoken_text` was played. `unspoken_text` was cut.

| Field | Required | Notes |
|---|---|---|
| `spoken_text` | yes | Audio that played |
| `unspoken_text` | yes | Audio that was dropped |

### `stage.changed`

The conversation moved to another stage.

| Field | Required | Notes |
|---|---|---|
| `stage` | yes | One of the stages below |

Stored with extra keys that the call page journey uses: `previous` (the stage before), `card_id` (the card in focus, or null) and, when the server made the move itself instead of the model, `by` set to `server`. The first reply always moves the call from greeting to discovery this way.

### `tool.called`

The model called a tool. Tool names are the `name` values in `contracts/tools.json`.

| Field | Required | Notes |
|---|---|---|
| `name` | yes | Tool name |
| `arguments` | yes | Object passed to the tool |

Stored arguments are trimmed: phone numbers keep the last four digits, and arguments that look like a PAN, Aadhaar, card number, CVV or OTP are replaced by `{"redacted": true}`. `move_stage` is also stored, although it is not in `contracts/tools.json`.

### `tool.result`

The tool finished. The result shape is `{ok, data?, error?}`. `error` has `code` and `message_for_agent` (for the model, not the caller).

| Field | Required | Notes |
|---|---|---|
| `name` | yes | Tool name |
| `ok` | yes | Whether the tool succeeded |
| `data` | no | Tool-specific object |
| `error` | no | `{code, message_for_agent}` when `ok` is false |

### `guardrail.triggered`

A guardrail fired. `payload` is a `GuardrailFlag`: `rule_id`, `kind`, `severity`, `action`, `detail`.

`kind` is `off_topic`, `injection`, `pii`, `fact_mismatch`, `prohibited_claim`, `missing_disclosure`, or `eligibility_claim`.

`severity` is `info`, `warn`, or `block`. `action` is `allow`, `rewrite`, `block`, or `steer`.

### `retrieval.done`

Retrieval finished for a turn. Chunk ids only. The chunk text stays on `RetrievalResult`.

| Field | Required | Notes |
|---|---|---|
| `chunk_ids` | yes | Ids of the chunks used |
| `latency_ms` | yes | Retrieval time |
| `speculative_hit` | yes | True when a speculative result was reused |

### `card.recommended`

A real offer was read out. Not emitted for a service or complaint call, and not based on `expected_top_card_id`.

| Field | Required | Notes |
|---|---|---|
| `card_id` | yes | Catalog slug |
| `kind` | yes | `new_card`, `upgrade`, or `fd_path` |
| `eligibility_status` | yes | `likely_eligible`, `unlikely`, or `need_more_info` |
| `fit_reasons` | yes | Short reasons from the catalog |

### `lead.captured`

A lead was stored.

| Field | Required | Notes |
|---|---|---|
| `lead_id` | yes | UUIDv7 |
| `card_id` | yes | Catalog slug |

### `callback.scheduled`

A callback was stored.

| Field | Required | Notes |
|---|---|---|
| `callback_id` | yes | UUIDv7 |
| `scheduled_for` | yes | UTC timestamp |

### `error`

A failure on the call. `code` `sarvam_credits_exhausted` is the Sarvam HTTP 402 case.

| Field | Required | Notes |
|---|---|---|
| `code` | yes | Stable error code |
| `message` | yes | Short description |

## Conversation stages

Used by `stage.changed`, `Call.stage_reached`, and the `stage` UI message:

`greeting`, `discovery`, `recommend`, `service`, `explain`, `objection`, `close`, `wrap_up`.

## End reasons

`user_hangup`, `agent_end`, `timeout`, `error`, `idle`.

Same enum on `Call.end_reason`, `end_call`, and the `call_ending` UI message.

## Outcomes

`lead_captured`, `callback_scheduled`, `info_only`, `not_interested`, `dropped`.

Same enum on `Call.outcome` and `CallEval.outcome`.

## Not in this catalog

`recording.deleted` is named by the admin API when a recording is removed. It is not a `CallEvent.type`.
