# Implementation Tasks

## 1. Core Infrastructure

- [x] 1.1 Create `ResolutionModes` enum in `interfaces.py` (Strict, Accept)
- [x] 1.2 Add `resolution_mode` field to `Context` dataclass (default Accept)
- [x] 1.3 Define error/warning types for resolution failures

## 2. STRICT Mode Implementation

- [x] 2.1 Add detection for unresolved `ForwardRef` objects
- [x] 2.2 Add detection for string annotations
- [x] 2.3 Implement notifier integration for resolution failures
- [x] 2.4 Add tests for STRICT mode behavior

## 3. ACCEPT Mode with FORWARDREF

- [x] 3.1 Use `typing_extensions.get_annotations` with FORWARDREF format
- [x] 3.2 Integrate `typing_extensions.evaluate_forward_ref` for ForwardRef processing
- [x] 3.3 Add configurable globals/locals for evaluation context
- [x] 3.4 Implement graceful handling when ForwardRef cannot be resolved
- [x] 3.5 Add tests for ACCEPT mode with forward references

## 4. Documentation

- [x] 4.1 Update architecture docs with resolution mode details
- [x] 4.2 Add examples showing STRICT vs ACCEPT mode behavior
- [x] 4.3 Document migration path for existing codebases

## 5. Deferred

- [ ] 5.1 PARSE mode (AST-based string annotation parsing) — future enhancement
