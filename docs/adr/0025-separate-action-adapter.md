# ADR-0025: Separate Action Adapter

- Status: Accepted
- Date: 2026-12-11

## Context
Resource参照と状態変更は権限・副作用・承認・再試行の要件が異なる。既存APIの活用と安全な取引制御を両立する必要がある。

## Decision
Resource Adapterとは独立したAction Adapterを定義する。Resource Executorは参照のみを担当し、Action Gatewayが検証済みAction Adapterを介して状態変更を実行する。ドメインが最終認可を保持し、リスク・ポリシーに応じて承認を要求する。重大操作にはドメイン側の取引内容固定、承認との結合、Commit時の再検証、冪等性が必要である。既存APIを包むだけではこれらを保証できない場合、重大操作を拒否する。AIやResource Adapterに状態変更権限を与えない。AIは計画や提案を生成できるが、実行権限・承認を生成できない。具体的なメソッド名、メッセージ形式、低リスク実行契約は詳細仕様で定義する。PoCは模擬操作のみ。

## Alternatives
Unified Adapter、Native Action Protocol必須。

## Consequences
最小権限と既存APIの再利用を両立しやすい。一方、Adapterごとの適合性検証、失敗時の状態照会、取引制御の実装が必要となる。インターフェース分離だけでは権限分離を保証しないため、実行時にも強制する。

## Related
[Architecture](../architecture.md) / [ADR-0012](0012-action-gateway.md) / [ADR-0013](0013-prepare-commit.md) / [ADR-0017](0017-security-trust.md) / [ADR-0019](0019-adapter-based-resource-access.md)
