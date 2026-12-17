# Operation checks by stack

Use the section matching the registered operation. Record the path that applies to the specified version and environment.

## Java and Spring

Combine application prefixes, controller or JAX-RS class paths, method annotations and HTTP method constraints. Check the injected implementation, security filters, request binding, validation and exception mapping. Verify where the transaction begins and ends relative to callbacks and the returned response.

## Python

Compose router mounts, prefixes and decorators. Follow dependency injection, middleware and exception handlers. For asynchronous work, distinguish tasks awaited before return from work scheduled for later. Inspect the worker registration and retry policy before describing the final effect.

## TypeScript and JavaScript

Compose nested routers in registration order. Trace middleware that can end a request early or change the response. Follow promise handling and error propagation. On the client, compare interceptors, response parsing and the branch that determines what the user sees.

## Data pipelines and analytics

For an ETL step, compare input and output grain, join keys, time windows, null handling and aggregation. For a DAX measure, inspect filter context, relationship direction and any formula that changes the active filters. Keep model refresh separate from calculation at read time.

## Tests

Follow Cucumber scenarios to step definitions and assertions. For JUnit, pytest and Jest, identify fixture setup, mocked boundaries and the state or interaction asserted. A test checking a dispatched call can leave its downstream result unverified.
