# ADR-0024: Distributed State

- Status: Accepted
- Date: 2026-12-11

## Context
操作状態、実行状態、業務データは寿命・所有者・信頼境界が異なる。中央セッションへの依存はDeployment Independentと整合しにくい。

## Decision
責務に応じて状態を分散管理する。ClientはLocal UI、Navigation、Intentを管理する。Engineは必要なExecution、派生Presentation、Plan Cacheを管理し、可能な限りステートレスとする。DomainはResource、Account、Transactionおよび最終認可を管理する。派生状態は業務データの正本ではない。Client提供状態を認可の根拠とせず、更新時に検証・競合制御を行う。論理的責務は物理配置を制限しない。永続化方式・同期プロトコル・Revision形式は詳細仕様で決定する。

## Alternatives
Server Stateful、Client Statefulのみ。

## Consequences
責務分離、ローカル応答性、配置の自由度を維持できる。一方、状態の寿命・競合・再同期・権限境界の定義が必要となる。

## Related
[Architecture](../architecture.md) / [ADR-0011](0011-layered-cache.md) / [ADR-0018](0018-deployment-independent.md) / [ADR-0023](0023-hybrid-interaction.md)
