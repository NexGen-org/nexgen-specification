# ADR-0020: Hybrid Semantics

- Status: Accepted
- Date: 2026-12-11

## Context
構造や単位が異なるResourceの意味を扱う。

## Decision
ドメイン独自の意味定義を許容し、既存の意味体系へのマッピングを任意とする。Schema・Semantics・Resourceを分離する。AI推論は補助とし、価格・単位・契約条件など重要な情報は推論のみで確定しない。単位変換・比較は検証済みの決定的処理で行う。

## Alternatives
AI推論のみ、共通Ontology必須

## Consequences
自由度を維持するが、意味定義の品質と検証が必要。

## Related
[Architecture v0.1](../architecture.md) / [ADR index](README.md)
