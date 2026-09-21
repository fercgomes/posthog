import atexit
import os
from functools import lru_cache

from django.conf import settings
from posthoganalytics import Posthog


@lru_cache
def get_ai_observability_client() -> Posthog | None:
    project_token = os.getenv("POSTHOG_API_KEY")
    host = os.getenv("POSTHOG_HOST")

    if not project_token or not host:
        if settings.DEBUG:
            missing_variable = "POSTHOG_API_KEY" if not project_token else "POSTHOG_HOST"
            raise RuntimeError(
                f"{missing_variable} variable required by PostHog is missing or un-configured, "
                f"this causes events to be silently missed. This error stops appearing once {missing_variable} is configured"
            )
        return None

    client = Posthog(project_token, host=host, enable_exception_autocapture=True)
    atexit.register(client.shutdown)
    return client
