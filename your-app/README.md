# 基本情報（科目A・セキュリティ・NW）用語＆対策クイック確認アプリ（進捗管理統合版）

## このアプリは何か
基本情報技術者試験（科目A・セキュリティ・ネットワーク分野）の受験者が、用語の意味や違い、対策のポイントを確認しつつ、SQLite＋Function Callingで学習進捗（タスクの確認・追加・完了更新）も管理できるWebアプリです。

## 使い方
### 用語・対策Q&A（`/api/ask`）
- 質問例1：「SQLインジェクションとは何ですか？」 → 学習ノートをもとに概要と対策を回答します。
- 質問例2：「共通鍵暗号方式と公開鍵暗号方式の違いは？」 → 複数スライドを参照して比較します。
- 質問例3：「来年度の試験の申込締切日はいつ？」 → 根拠がないため回答を保留します。

### 学習進捗の相談・更新（`/api/progress/ask`, `/api/progress/tasks`）
- 例：「未完了のタスクを教えて」「ID 4を完了にして」「ネットワーク復習を追加して」
- 初期タスクは基本情報対策（科目A過去問・セキュリティ復習・NW整理・科目Bトレース・苦手用語・模試振り返り）を設定しています。

## 起動手順
1. ターミナルで `export OPENAI_API_KEY=sk-********` を実行する（APIキーはファイルに書かない）
2. `cd your-app/keyword-app`
3. `python init_db.py`（資料を変更したときは毎回実行する）
4. `python main.py` を実行し、「ポート」タブから8001番を開く

## 出発点にした sample-app と狙ったレベル
- 出発点：`keyword-app` をベースに、`progress-app`（SQLite + Function Calling）を統合
- 狙ったレベル：レベル3以上（RAG/検索＋ツール呼び出し・DB永続化の統合）

## 変えた場所
| ファイル | 変えたこと | 理由 |
|---|---|---|
| `your-app/keyword-app/data/fe_notes.md` | 基本情報（セキュリティ・NW）の学習ノートをMarp形式で追加 | 自分の題材に合わせた根拠資料を用意するため |
| `your-app/keyword-app/llm.py` (`INSTRUCTIONS`) | 学習ノートを根拠に答える指示と定型応答文に変更 | 題材と根拠不足時の応答ルールに合わせるため |
| `your-app/keyword-app/progress_db.py` | `progress-app` から移植し、初期タスクを基本情報対策向けに変更 | 学習進捗をSQLiteで永続化するため |
| `your-app/keyword-app/progress_llm.py` | `progress-app` の `llm.py` を移植 | Function Callingでタスク照会・追加・完了更新を行うため |
| `your-app/keyword-app/main.py` | `/api/progress/tasks` と `/api/progress/ask` を追加し、`progress.db` を初期化 | 既存検索APIと進捗APIを同一サーバー（8001番）で動かすため |
| `your-app/keyword-app/static/index.html` | タイトル・見出し・説明文・送信注意書きと、進捗操作欄（ID分離）を追加 | 題材反映と既存UIとのID衝突回避のため |
| `your-app/keyword-app/static/app.js` | `/api/progress/ask` 送信と `/api/progress/tasks` 一覧表示・更新を追加 | 画面からAI経由の進捗更新とDB反映を確認するため |

## 評価と限界
- 評価用質問10問の結果：（最終確認時に追記）
- できないこと・作らない機能：会話履歴の保存、ログイン認証、外部公開、Web画面からの資料編集機能は作らない。また、登録した学習ノート以外の最新試験日程や一般知識には回答しない。

## 資料の出典
自分が学習用にまとめたIT・セキュリティ・ネットワークの用語解説ノート（Marp形式のMarkdown、1スライド1000文字以内）。自作資料のため利用許可の問題はなく、実在の人物の個人情報や機密情報は含まない。