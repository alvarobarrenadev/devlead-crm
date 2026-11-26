"""Static files storage used in production (collectstatic on Render)."""

from whitenoise.storage import CompressedManifestStaticFilesStorage


class StaticFilesStorage(CompressedManifestStaticFilesStorage):
    """Hashed and compressed static files, without rewriting JavaScript.

    The vendored Chart.js build references a source map that is not distributed
    with the project; rewriting JS references would make collectstatic fail on it.
    CSS references (``@import`` and ``url()``) are still hashed.
    """

    patterns = tuple(
        (extension, rules)
        for extension, rules in CompressedManifestStaticFilesStorage.patterns
        if extension != "*.js"
    )
