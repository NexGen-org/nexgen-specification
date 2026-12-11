# ADR-0022: Baseline + Negotiation

- Status: Accepted
- Date: 2026-12-11

## Context
クライアントの能力差と基本互換性を両立する。

## Decision
最低限の意味上の能力を共通化し、追加能力と対応プロトコルを動的に通知・解決する。未対応時は意味を維持したフォールバックを優先し、互換性がなければ明示エラーとする。能力の自己申告は認可の根拠ではない。Trusted UI未対応の場合は必要な承認を伴う操作を確定しない。

## Alternatives
固定クライアント、動的交渉のみ

## Consequences
互換性と拡張性を両立するが、能力・バージョンの検証が必要。

## Related
[Architecture v0.1](../architecture.md) / [ADR index](README.md)
