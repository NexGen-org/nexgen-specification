# ADR-0023: Hybrid Interaction

- Status: Accepted
- Date: 2026-12-11

## Context
すべてのUI操作にAIを使用すると遅延・コストが増える。

## Decision
ローカル操作、Intent更新、Intent再解決、Resource移動、Action要求を分類し、適切な処理経路に振り分ける。定義済みの操作は決定的に処理し、必要な場合のみAIで再計画する。イベントと更新計画を検証し、ActionはAction Gatewayを経由する。

## Alternatives
Event Drivenのみ、Intent Drivenのみ

## Consequences
操作性と柔軟性を両立するが、イベント契約、競合制御、再検証が必要。

## Related
[Architecture v0.1](../architecture.md) / [ADR index](README.md)
