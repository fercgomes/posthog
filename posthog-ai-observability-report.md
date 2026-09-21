# PostHog AI Observability setup

## Status

**Wired, awaiting a live LLM turn for runtime verification.** No model request was made during this setup.

## Integration selected

- **Workflow:** `ai-observability-langgraph-python`
- **Reason:** The Python application uses LangGraph to execute its primary assistant workflows, with LangChain and provider SDKs beneath it. LangGraph is the higher-level abstraction, so its callback integration preserves graph, tool, and generation hierarchy.
- **SDK:** The repository already includes `posthoganalytics==7.4.3`, including the LangChain/LangGraph callback support. No dependency or lockfile change was needed.

## Changes made

- Added `ee/hogai/observability.py`.
  - Creates a dedicated `Posthog` client from `POSTHOG_API_KEY` and `POSTHOG_HOST`.
  - Enables exception autocapture and registers shutdown at process exit to flush buffered events.
  - In production, leaves AI observability disabled when configuration is absent. In development, an invoked assistant turn reports the missing configuration variable clearly.
- Updated `ee/hogai/core/runner.py`.
  - The shared `BaseAgentRunner` now uses the dedicated client when configured, while retaining the existing callback selection as its fallback.
  - Each graph invocation attaches the existing LangGraph `CallbackHandler`, which preserves the existing analytics contract:
    - `conversation.id` is the AI session ID, grouping multiple turns in a conversation.
    - The authenticated user's stable `distinct_id` attributes generations.
    - Each graph invocation forms one trace; nested model calls and LangGraph tool runs are emitted beneath it.
- Configured `POSTHOG_API_KEY` and `POSTHOG_HOST` in the local `.env` file using the supplied Project 17 settings. The token is not present in source code.
- Added `.posthog-wizard-cache/.posthog-ai.json` to record the LangGraph integration entry point.

## Verification

- Confirmed the configured environment variable names are present in `.env`.
- Reviewed the callback import and wiring in the changed modules.
- No live LLM call was made because its provider credentials are not available to this setup process.
- The repository's `mypy-check` script could not be invoked through the available scoped verification command policy, so a full project type check was not run.

## Runtime check

1. Trigger one assistant turn through the existing **create-and-query-insight** assistant action (`MaxToolsViewSet.create_and_query_insight`) or through the corresponding product UI.
2. In PostHog, open **AI Observability → Traces** and inspect the newest trace.
3. Confirm that:
   - the trace contains the model generation(s) for that turn;
   - tool executions appear as nested spans when the assistant uses tools;
   - a second turn in the same conversation has the same `$ai_session_id`;
   - the generated events use the authenticated user's stable distinct ID.

No existing PostHog initialization, identify calls, capture calls, or dashboards were modified.
