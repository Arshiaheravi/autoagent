"""Lazy accessor for the optional Anthropic SDK.

The ``anthropic`` package is an optional dependency (the ``[llm]`` extra). LLM
features import it through :func:`import_anthropic` so that modules which merely
reference Claude at a call site still import cleanly when the extra is absent —
the ImportError is raised only when an LLM call is actually attempted.
"""


def import_anthropic():
    """Return the ``anthropic`` module, or raise a helpful ImportError.

    Install the extra with ``pip install 'autoagent-agency[llm]'``.
    """
    try:
        import anthropic
    except ModuleNotFoundError as e:  # pragma: no cover - trivial guard
        raise ModuleNotFoundError(
            "The 'anthropic' package is required for LLM features. "
            "Install it with: pip install 'autoagent-agency[llm]'"
        ) from e
    return anthropic
