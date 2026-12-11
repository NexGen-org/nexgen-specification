# ADR-0027: Layered Versioning

- Status: Accepted
- Date: 2026-12-11

## Context
共通仕様、ドメインの定義、UIプロトコル、実装、業務データは独立して変更される。全体の単一バージョンでは独立性を損ない、完全に独立した共通契約では互換性管理が複雑になる。

## Decision
共通仕様のバージョンとドメイン固有定義のバージョン・Revisionを分離する。共通仕様、Resource Schema、Presentation Catalog、Reference ImplementationはSemantic Versioningを基本とし、Domain Context、Semantic Definition、Resource DataはRevisionで変更を識別する。Resource DataではHTTP ETagも利用できる。Adapterと外部UIプロトコルのバージョンは独立管理する。Revisionの連番性は要求しない。互換性は明示的に検証し、非対応の場合は交渉済みの代替経路または明示エラーとする。キャッシュは依存する仕様・定義・データ・認可境界に従い再検証し、認可は省略しない。SemVerの0.xは安定互換を保証しない。具体的なワイヤ形式、対応範囲、交渉アルゴリズム、移行規則は詳細仕様で定義する。

## Alternatives
Global Version、Independent Versionのみ。

## Consequences
独立更新と共通契約の管理を両立する。互換性マトリクス、依存関係の追跡、移行テストが必要となる。

## Related
[Architecture](../architecture.md) / [ADR-0011](0011-layered-cache.md) / [ADR-0022](0022-baseline-negotiation.md) / [ADR-0026](0026-policy-based-recovery.md)

## References
- https://semver.org/spec/v2.0.0.html
- https://www.rfc-editor.org/rfc/rfc9110.html
