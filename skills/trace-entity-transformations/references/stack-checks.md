# Field tracing by stack

Follow the selected value through each applicable representation. Identify where data is discarded, where defaults enter and which changes are reversible.

## Java and Spring

Check request converters, Jackson names and inclusion settings, validation order and MapStruct configuration. Inspect generated implementations when available. Qualify implicit mappings when only the declaration is visible. Follow JPA attribute converters, entity callbacks, storage mappings and read projections.

## Python

Check Pydantic validation and serialization aliases, default factories, field validators and export options. Compare an omitted value with an explicit default or null. Follow dataclass conversions, ORM hooks, task serialization and the reader’s reconstruction of the value.

## TypeScript and JavaScript

Track form state through spread order, property deletion, runtime validation, generated clients, interceptors and JSON conversion. Check omitted properties and array elements separately. Follow response parsing and rendering for masking, formatting and fallbacks. Types alone do not establish wire behavior.

## Storage and tests

Resolve active Liquibase includes and contexts. Compare effective column types, defaults, constraints, backfills, triggers and views with the actual write and read queries. Check precision, timezone handling and conversion of missing values.

Inspect the concrete expected values in Jest, JUnit, Python tests or Cucumber step definitions. Identify whether each assertion sees an in-memory value, a serialized payload, a committed row or a later projection.
