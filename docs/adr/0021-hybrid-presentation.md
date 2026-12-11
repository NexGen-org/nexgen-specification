# ADR-0021: Hybrid Presentation

- Status: Accepted
- Date: 2026-12-11

## Context
端末やプロトコルによって最適な表現が異なる。

## Decision
Presentation IRは表示目的を中心とし、必要に応じてコンポーネントやレイアウトのヒントを含める。ヒントはクライアントの能力・Catalog・安全性に従い解決する。CoreはUIプロトコル非依存とし、Trusted UIの承認内容はAIの制御対象外とする。

## Alternatives
Component Treeのみ、Semantic Presentationのみ

## Consequences
柔軟性と再利用性が向上するが、表示目的の解決とフォールバックが必要。

## Related
[Architecture v0.1](../architecture.md) / [ADR index](README.md)
