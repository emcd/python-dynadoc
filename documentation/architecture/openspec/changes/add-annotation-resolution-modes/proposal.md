# Change: Add Annotation Resolution Modes

## Why

Dynadoc currently accepts annotations as-is, including unresolved `ForwardRef`
objects and stringified annotations. This limits documentation quality for
codebases using forward references or string annotations. A configurable
resolution mode would enable stricter validation and richer documentation
extraction.

With `typing-extensions >= 4.13.0` now required (see `add-python314-annotation-support`),
FORWARDREF format is always available. ACCEPT mode will use FORWARDREF format
by default, providing better forward reference handling automatically.

## What Changes

- Add `ResolutionModes` enum in `interfaces.py` with `Strict` and `Accept`
  modes (PARSE deferred)
- Add `resolution_mode` field to `Context` (default `Accept`)
- ACCEPT mode resolves forward references when possible, else falls back
  silently to the unresolved form
- STRICT mode issues admonitions for unresolved ForwardRef objects and
  string annotations, documenting the unresolved form
- Builds on `add-python314-annotation-support` (FORWARDREF access and
  `evaluate_forward_ref` integration) for the resolution machinery

## Impact

- Affected specs: `annotation-extraction`, `introspection`
- Affected code: `introspection.py`, `context.py`, `interfaces.py`
- Depends on: `add-python314-annotation-support`
