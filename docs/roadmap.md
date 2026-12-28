# NexGen v0.1 Roadmap

## 旧実装と新規構築（Greenfield）
- data-transformとmarkup-generatorは旧PoCの比較・履歴保存用とする。旧環境を廃止し、新しいリファレンス実装を独立した環境に新規構築する。既存Worker・KV・資格情報・PageContextを流用せず、段階的なインプレース移行は行わない。
- 旧環境の稼働状況、依存先、共有リソース、ルート、必要なデータの保持・バックアップ、資格情報の失効を確認してから廃止作業を行う。外部Domain運営者の資産や他サービスの共有リソースは管理対象外。実際の停止・削除は未実施。
- 新しいリファレンス実装はEngine WorkerとWeb Clientを初期デプロイ対象とする。独立ドメインは別リポジトリ・別デプロイの検証サービスとし、DB・業務ロジック・ホスティングをNexGenの管理対象に含めない。物理構成は仕様で強制しない。
- 旧公開デモは廃止予定。稼働状況は未確認で、新仕様の実装済み機能として扱わない。

## 最小PoCと段階的実装
[Minimum PoC plan](https://github.com/NexGen-org/nexgen/blob/main/docs/poc/plan.md)を読み取りPoCの実装順序・範囲・合格条件の正本とする。最初にLocalで1ドメインの縦切りを実装し、AIと2つ目の独立ドメインを追加してStagingで検証する。公開モックデータ、許可済みDomain、REST、固定A2UIプロファイルのみ。キャッシュ最適化・ストリーミング等は縦切り後、Actionは別の模擬操作段階とする。追加機能は実測・要件がある場合に段階的に導入し、ADRの採用は全機能の初期実装を意味しない。

## 基本設計レビューの終了と次工程（2026-12-28 JST）

横断レビューと[独立レビュー](reviews/v0.1-independent-review-2026-12-28.md)は完了。IR-001〜005をすべて採用し、[既存改善バックログ](reviews/v0.1-architecture-review.md)に統合する。既存の共通ADR 27件・インフラADR 9件のDecisionは維持。基本設計レビュー工程を終了し、M0の詳細契約設計へ進む（指摘の実装・検証は未完了）。

- M0：[Domain Manifest/Registry初期契約](../specification/v0.1/domain/README.md)採用済み（構造Schema・fixture確認済み、実装検証未完了）。[Resource Contract / Semantics初期契約](../specification/v0.1/resource/README.md)採用済み（EC/不動産offline fixture確認、実装試験未完了）。[Intent Contract / Intent Resolver初期契約](../specification/v0.1/intent/README.md)採用済み（offline fixture確認、実AI・実装試験未完了）。[Execution Plan / Validation初期契約](../specification/v0.1/plan/README.md)採用済み（offline Plan/ResultとM3再利用境界fixture確認、実装未検証）。[Presentation IR / Presentation Generator初期契約](../specification/v0.1/presentation/README.md)採用済み（offline fixture、固定A2UI 1.0 wire target、実SDK/Renderer未検証）。[Event / Error Profile・State Synchronization初期契約](../specification/v0.1/event/README.md)採用済み（offline fixture、HTTP・状態/Revision・Error・固定Profile契約。実行時未検証）。次にM0横断レビュー・完了判定を行う。主要契約の採用は実装検証完了を意味しない。
- M1/M2：最小読み取り縦切りと実AI・独立2ドメインで意味適合性、異常入力拒否、Domain追加工数とCore/Adapter/設定の変更範囲を検証。
- M3：固定テンプレート＋RESTを含む比較評価、公開かつ再利用許可済みContext/Plan Cache、安全な失効時再検証、Stagingのアクセス・費用制限を検証。Resource/Presentation CacheはM4の必要性評価以降。
- 旧環境の廃止と資格情報の失効確認は別の運用作業とし、新規構築の前提に旧環境を置かない。

## 実装順序
1. リファレンス実装のインフラ・非機能要件設計（[Infrastructure](https://github.com/NexGen-org/nexgen/tree/main/docs/infrastructure)）。初期インフラADR 9件は採用済み。[横断レビュー](reviews/v0.1-architecture-review.md)は完了し、指摘事項は記録済み。P0契約・信頼境界の改善、詳細設計、正式なJSON Schema・API契約の設計が次の工程。
2. 旧環境の廃止計画と旧資格情報の失効・露出可能性の調査（稼働状況・公開範囲は未確認）。新環境はクリーンに構築し、旧コードの改修・インプレース移行を新仕様実装の前提にしない。リファレンス実装では [INFRA-0004: Layered Trust Architecture](https://github.com/NexGen-org/nexgen/blob/main/docs/adr/INFRA-0004.md) を採用済み。信頼境界別の検証・最小権限・Secrets管理を具体化し、初期の公開データ読み取りPoCと後続の模擬Actionを分離する。Domain内部のセキュリティ運用は各運営者の責務。
3. CI/CDとEngine/Clientのインフラ構築、Resource First、Domain Context、Intent Resolver、Hybrid Planner、Validator、A2UI Adapter、Web Client。独立ドメインとのHTTPS相互運用を検証する。リファレンス実装では [INFRA-0005: Hybrid Environment](https://github.com/NexGen-org/nexgen/blob/main/docs/adr/INFRA-0005.md) を採用済み。Local/Stagingを初期構成とし、Productionは正式公開時、Preview/Evaluationは必要時に追加する。評価条件をバージョン管理し、環境間のSecrets・キャッシュ・権限を分離する。[INFRA-0006: Progressive IaC](https://github.com/NexGen-org/nexgen/blob/main/docs/adr/INFRA-0006.md) を採用済み。初期の構成管理とCI/CDをコード化し、追加IaCは必要時に導入する。決定的な契約・セキュリティテストとAI評価を区別する。
4. 最小読み取りPoCの検証と公開Context/Plan Cacheの比較。残りのLayered Cache、ストリーミング、差分更新、SSR/SEOは後続の最適化として必要性を検証。リファレンス実装では [INFRA-0003: Purpose Based Storage](https://github.com/NexGen-org/nexgen/blob/main/docs/adr/INFRA-0003.md) を採用済み。公開・派生キャッシュの初期候補はWorkers KVとし、Engine固有の永続化は必要時にのみ追加する。共通仕様にストレージ製品を強制しない。[INFRA-0007: Hybrid Observability](https://github.com/NexGen-org/nexgen/blob/main/docs/adr/INFRA-0007.md) を採用済み。基盤標準監視と共通計装を組み合わせ、Engine各段階・外部呼び出し・Client描画を計測する。ドメイン内部の監視は対象外。[INFRA-0008: Progressive Resilience](https://github.com/NexGen-org/nexgen/blob/main/docs/adr/INFRA-0008.md) を採用済み。制限付きの回復・安全な縮退・拒否を基本とし、追加冗長化は実測や要件に応じて導入する。Engine/Clientの復旧を対象とし、Domain内部の復旧は運営者の責務。[INFRA-0009: Adaptive Cost Control](https://github.com/NexGen-org/nexgen/blob/main/docs/adr/INFRA-0009.md) を採用済み。実行上限、利用量計測、安全なキャッシュ・ルール再利用を初期に導入し、高度な費用制御は必要時に追加する。予算額・制限値は未確定。
5. Action Gateway、Prepare/Commit、Trusted UI、模擬購入・認可テスト。実決済・事前委譲はPoC対象外。
6. 検証結果をv0.2とADRへ反映。

## 暫定PoC目標（未合意の数値を含む）
- 独立した2ドメイン以上との相互運用、同一Resourceで3種類以上のUI。サンプルドメインの運営はコア実装と分離する。
- キャッシュ済み初回表示1秒以内、キャッシュミス時の初回有用表示3秒以内。
- 旧環境を維持することなく、必要時は隔離した安全な比較用実装・公開または合成データで旧HTML方式を再現する。固定テンプレート＋RESTも対照群に加え、同一データ・ネットワーク・必須表示要件・負荷条件（AI方式間は可能な限り同一モデル）で比較し、生成トークン数、TTFB、初回有用表示、描画完了、Workers CPU、クライアントCPU、コストを測定。冷・温キャッシュを分け、p50/p95を記録する。
- 再利用可能な構造化Intent/PlanのキャッシュヒットでLLM呼び出し0回。
- 元データとの不整合を防ぎ、ドメイン間不正アクセスを拒否する。読み取りPoCではすべての状態変更要求を拒否する。模擬Action段階では未承認重大操作の試験ケースをすべて拒否する。
- 目標は未実測であり、性能保証ではない。

## 文書管理
このリポジトリを仕様の正本とする。リファレンス実装は [NexGen-org/nexgen](https://github.com/NexGen-org/nexgen) に配置する。旧2リポジトリは比較用PoCとして保存する。仕様変更はADRで追跡する。

## M0横断レビュー disposition
[M0-R01〜R08](reviews/v0.1-m0-contract-review-2026-12-28.md)を採用。M0は改訂契約ベースライン、M1は実SDK lock/renderer/状態/REST、M2は独立Domain接続前のDNS/egress・事前登録AI評価、M3は比較条件/キャッシュ鮮度・安全性/性能評価を必須ゲートとする。数値目標は測定前に合意し、実測結果は未確認。

### M0完了判定
[M0独立レビュー最終処置](reviews/v0.1-m0-completion-2026-12-28.md)によりM0設計完了。M1は新規Local単一プロセス・同一originの状態管理、1モックDomain、決定的Default/Structured Intent→Plan→REST→Result→Presentation/Eventから開始。M0R-006/007/008はM1受入条件（未検証）。本番運用、実AI、性能は未検証。
