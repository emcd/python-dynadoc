# Annotation Extraction

## Purpose
Extracts documentation and metadata from Python type annotations, enabling rich, inline documentation that is processed into standard docstring formats.

## Requirements

### Requirement: Doc Extraction
`Doc` objects embedded in `Annotated` types SHALL be extracted and used as documentation text.

Priority: Critical

#### Scenario: Single Doc Object
- **WHEN** an annotation is `Annotated[T, Doc("description")]`
- **THEN** "description" is extracted as the documentation text

#### Scenario: Multiple Doc Objects
- **WHEN** an annotation has multiple `Doc` objects
- **THEN** their contents are concatenated with proper spacing
- **AND** multiline descriptions are indented correctly

### Requirement: Raises Documentation
`Raises` annotations in return types SHALL document exceptions that may be raised.

Priority: Critical

#### Scenario: Single Exception
- **WHEN** the return annotation includes `Raises(ExceptionClass, "description")`
- **THEN** a `:raises ExceptionClass:` field is generated with the description

#### Scenario: Multiple Exceptions
- **WHEN** multiple `Raises` annotations are present
- **THEN** each is processed independently and added to the docstring

#### Scenario: Exception Sequence
- **WHEN** `Raises` is initialized with a sequence of exception classes
- **THEN** they are documented as a Union of exceptions

### Requirement: Complex Type Reduction
Complex generic types SHALL be reduced to a readable format for documentation.

Priority: High

#### Scenario: Union Types
- **WHEN** a type is `Union[A, B]` or `A | B`
- **THEN** it is rendered as `A | B` in the documentation

#### Scenario: Generic Types
- **WHEN** a type is `Container[ElementType]`
- **THEN** it is rendered with its generic arguments recursively reduced

#### Scenario: Forward References
- **WHEN** a type is a `ForwardRef` or string annotation
- **THEN** a resolvable `ForwardRef` is rendered as its resolved type
- **AND** an unresolvable `ForwardRef` or string annotation is rendered as its string representation
- **AND** infinite recursion from cycles is prevented via cache

### Requirement: Cycle Detection
The system SHALL detect and handle reference cycles in annotations.

Priority: Critical

#### Scenario: Recursive Types
- **WHEN** a type definition refers to itself
- **THEN** infinite recursion is prevented
- **AND** the type is represented as `Any` or a string reference in documentation

### Requirement: Malformed Annotation Handling
The system SHALL handle invalid or malformed annotations gracefully.

Priority: High

#### Scenario: Invalid Metadata
- **WHEN** annotation metadata is invalid (e.g., non-Doc object where expected)
- **THEN** a warning is issued via the notifier
- **AND** the invalid metadata is dropped from processing
- **AND** the process continues without crashing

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

#### Scenario: Deferred Access Executes Annotation Expressions
- **WHEN** running on Python 3.14+
- **AND** annotations are retrieved from lazily defined objects
- **THEN** annotation expressions may execute during access
- **AND** callers trust the annotated objects and their annotation inputs

### Requirement: Backward Compatibility via typing_extensions

The system SHALL use `typing_extensions` >= 4.14.0 to provide FORWARDREF
format support on Python 3.12-3.13.

Priority: Critical

#### Scenario: typing_extensions ForwardRef Support
- **WHEN** running on Python 3.12-3.13
- **AND** `typing_extensions` >= 4.14.0 is installed (required dependency)
- **THEN** the system uses `typing_extensions.get_annotations` with FORWARDREF format
- **AND** forward references are handled consistently across all Python versions

### Requirement: Resolution Mode Control

The system SHALL provide a configurable resolution mode that controls how
annotations are processed, particularly for forward references and string
annotations.

Priority: High

#### Scenario: STRICT Mode Flags Unresolved References
- **WHEN** resolution mode is set to `STRICT`
- **AND** an annotation contains an unresolved `ForwardRef` or string annotation
- **THEN** an admonition is issued via the notifier
- **AND** the annotation is documented with its unresolved form

#### Scenario: ACCEPT Mode Preserves Current Behavior
- **WHEN** resolution mode is set to `ACCEPT` (default)
- **AND** a `ForwardRef` resolves using available globals/locals
- **THEN** the resolved type is used for documentation generation
- **AND** unresolvable references are processed as-is, preserving backward compatibility
- **AND** unresolvable `ForwardRef` objects are documented using their `__forward_arg__` string

#### Scenario: Enhanced ACCEPT Mode Attempts Resolution
- **WHEN** resolution mode is set to `ACCEPT`
- **AND** `typing_extensions.evaluate_forward_ref` is available
- **THEN** the system attempts to resolve forward references
- **AND** resolution failures fall back to documenting the unresolved form

### Requirement: Forward Reference Resolution

The system SHALL attempt to resolve forward references using available
evaluation context when configured to do so.

Priority: High

#### Scenario: Successful Resolution
- **WHEN** a `ForwardRef` can be resolved using available globals/locals
- **THEN** the resolved type is used for documentation generation
- **AND** the documentation reflects the actual type rather than the reference string

#### Scenario: Resolution Failure Handling
- **WHEN** a `ForwardRef` cannot be resolved
- **AND** resolution mode is `STRICT`
- **AND** evaluation raised `AttributeError`, `NameError`, `SyntaxError`, or `TypeError`
- **THEN** an admonition is issued via the notifier
- **AND** the forward reference string is used as fallback documentation

#### Scenario: Silent Fallback in ACCEPT Mode
- **WHEN** a `ForwardRef` cannot be resolved
- **AND** resolution mode is `ACCEPT` (default)
- **AND** evaluation raised `AttributeError`, `NameError`, `SyntaxError`, or `TypeError`
- **THEN** no notification is issued
- **AND** the forward reference string is used as fallback documentation

#### Scenario: Custom Evaluation Context
- **WHEN** custom globals or locals are provided via `Context`
  (`resolver_globals`, `resolver_locals`)
- **THEN** the custom context is used for forward reference evaluation
- **AND** the custom context takes precedence over inferred context

#### Scenario: Resolution Executes Annotation Expressions
- **WHEN** a `ForwardRef` is resolved via evaluation
- **THEN** the annotation expression executes in the resolver namespaces
- **AND** callers trust the annotated objects, their annotation and
  reference inputs, and the configured resolver namespaces, as modes
  control diagnostics rather than safety
