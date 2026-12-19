# Wire protocol

PiRelay speaks two transports:

- **HTTP REST** for control lease, device queries and one-shot commands.
- **WebSocket** for real-time state broadcast and heartbeat exchange.

Request and response envelopes, command types, error codes and WebSocket
messages are specified in [`../docs/API_SPEC.md`](../docs/API_SPEC.md).

The protocol version is carried in the envelope (`api_version`), currently
`"1"`. Breaking changes bump the major version.
