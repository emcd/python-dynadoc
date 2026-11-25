## ADDED Requirements

### Requirement: Python 3.14+ Annotation Access

The system SHALL support Python 3.14+ lazy annotation evaluation via
`__annotate__` descriptor and `annotationlib` module.

Priority: Critical

#### Scenario: Lazy Annotation Access
- **WHEN** running on Python 3.14+
- **AND** an object has `__annotate__` descriptor
- **THEN** the system uses `typing_extensions.get_annotations` with appropriate format
- **AND** annotations are evaluated lazily on first access

#### Scenario: Forward Reference Format
- **WHEN** running on Python 3.14+
- **AND** FORWARDREF format is requested
- **THEN** the system returns annotations with ForwardRef proxy objects
- **AND** undefined names are represented as ForwardRef instances

#### Scenario: Source Format
- **WHEN** running on Python 3.14+
- **AND** SOURCE format is requested
- **THEN** the system returns annotations as source code strings
- **AND** documentation can use original source representation

#### Scenario: Deferred Access Executes Annotation Expressions
- **WHEN** running on Python 3.14+
- **AND** annotations are retrieved from lazily defined objects
- **THEN** annotation expressions may execute during access
- **AND** callers trust the annotated objects and their annotation inputs

### Requirement: Backward Compatibility via typing_extensions

The system SHALL use `typing_extensions` >= 4.13.0 to provide FORWARDREF
format support on Python 3.12-3.13.

Priority: Critical

#### Scenario: typing_extensions ForwardRef Support
- **WHEN** running on Python 3.10-3.13
- **AND** `typing_extensions` >= 4.13.0 is installed (required dependency)
- **THEN** the system uses `typing_extensions.get_annotations` with FORWARDREF format
- **AND** forward references are handled consistently across all Python versions

### Requirement: Forward Reference Resolution

The system SHALL handle forward references correctly in Python 3.14+
using FORWARDREF format when available.

Priority: High

#### Scenario: ForwardRef Proxy Handling
- **WHEN** an annotation contains ForwardRef proxy objects
- **THEN** the system processes them appropriately for documentation
- **AND** attempts to resolve them when possible

#### Scenario: Unresolvable Forward References
- **WHEN** a forward reference cannot be resolved
- **AND** resolution mode is `STRICT`
- **AND** evaluation raised `AttributeError`, `NameError`, `SyntaxError`, or `TypeError`
- **THEN** the system documents the reference using available information
- **AND** issues an admonition via the notifier

#### Scenario: Silent Fallback in ACCEPT Mode
- **WHEN** a forward reference cannot be resolved
- **AND** resolution mode is `ACCEPT` (default)
- **AND** evaluation raised `AttributeError`, `NameError`, `SyntaxError`, or `TypeError`
- **THEN** the system documents the reference using available information
- **AND** issues no notification

#### Scenario: Resolution Executes Annotation Expressions
- **WHEN** a `ForwardRef` is resolved via evaluation
- **THEN** the annotation expression executes in the resolver namespaces
- **AND** callers trust the annotated objects, their annotation and
  reference inputs, and the configured resolver namespaces, as modes
  control diagnostics rather than safety
