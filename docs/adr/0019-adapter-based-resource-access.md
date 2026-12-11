# ADR-0019: Adapter Based Resource Access

- Status: Accepted
- Date: 2026-12-11

## Context
既存APIの差異をCoreから分離する。

## Decision
共通Resource Access Interfaceを設け、検証済みのAdapterでドメイン固有APIに変換する。PoCはRESTのみ。GraphQL/MCPは将来候補。接続先・操作・パラメータは検証済み設定で決め、AIによる任意URL/API指定は禁止する。ドメインの認可を迂回しない。

## Alternatives
REST固定、専用Query Protocol固定

## Consequences
既存APIを再利用できるが、マッピングと応答検証、SSRF対策が必要。

## Related
[Architecture v0.1](../architecture.md) / [ADR index](README.md)
