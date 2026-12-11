# ADR-0026: Policy Based Recovery

- Status: Accepted
- Date: 2026-12-11

## Context
Discovery、Intent解決、計画、Resource取得、Presentation、Actionには異なる障害と依存関係がある。一律停止は可用性を損ない、無条件の継続は必須条件や信頼境界を侵害し得る。

## Decision
エラーの種類、依存関係、リスク、ポリシーに応じ、信頼されたプログラムが安全な再試行、制限付き再計画、フォールバック、部分結果、状態照会、拒否を選択する。AIはRecovery Policyや認可結果を変更できない。部分結果は依存関係と必須条件を満たし、不完全であることを明示できる場合のみ提供する。認証・認可・承認の失敗時は対象操作を拒否する。取引内容変更時は再承認し、Commit結果不明時は状態照会を優先する。状態変更の再試行は冪等性とドメインの実行契約が保証する場合に限る。再試行・再計画・実行時間には上限を設ける。エラーは機密情報を漏らさない形式で通知する。Error Envelope、エラーコード、上限値、HTTP Problem Detailsとの対応は詳細仕様で定義する。

## Alternatives
Fail Fastのみ、Best Effortのみ。

## Consequences
安全性を維持しつつ可用性を改善できる。一方、エラー分類、依存関係、予算、部分結果の表示、状態照会の契約を検証する必要がある。

## Related
[Architecture](../architecture.md) / [ADR-0007](0007-hybrid-planner.md) / [ADR-0013](0013-prepare-commit.md) / [ADR-0017](0017-security-trust.md) / [ADR-0025](0025-separate-action-adapter.md)
