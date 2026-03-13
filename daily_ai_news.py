#!/usr/bin/env python3
"""
毎日のAI最新ニュースサマリーツール
Grok API の x_search を使って、前日のXポストからAI関連の重要ニュースをまとめる
"""

import os
import sys
from datetime import datetime, timedelta

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

XAI_API_KEY = os.getenv("XAI_API_KEY")
if not XAI_API_KEY:
    print("エラー: XAI_API_KEY が設定されていません。")
    print(".env ファイルに XAI_API_KEY=your_api_key を設定してください。")
    sys.exit(1)

# 出力先ディレクトリ（オプション）
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "summaries")

# 対象日の計算（前日）
yesterday = datetime.now() - timedelta(days=1)
from_date = yesterday.strftime("%Y-%m-%d")
to_date = from_date  # 前日1日分のみ

PROMPT = f"""あなたはAI業界の専門アナリストです。
{from_date} のX（旧Twitter）のポストから、AI・人工知能に関する最も重要なニュースや動向をまとめてください。

以下のカテゴリに分けて、日本語で簡潔にまとめてください：

1. **新モデル・新サービスのリリース** - 新しいAIモデルやサービスの発表
2. **研究・技術の進展** - 注目すべき研究成果や技術的ブレークスルー
3. **業界動向・ビジネス** - 企業の動き、資金調達、提携など
4. **規制・政策** - AI規制や政府の政策に関するニュース
5. **注目の議論・意見** - AI業界で話題になっている議論やオピニオン

各項目には、元のポストへの参照（ユーザー名）を含めてください。
重要度が高い順に並べ、各カテゴリ最大5件までとしてください。
該当するニュースがないカテゴリは省略してください。

最後に「本日のハイライト」として、最も重要な3つのニュースを1行ずつで簡潔にまとめてください。"""


def fetch_ai_news_summary():
    """Grok API を使ってAIニュースのサマリーを取得する"""
    client = OpenAI(
        api_key=XAI_API_KEY,
        base_url="https://api.x.ai/v1",
    )

    response = client.responses.create(
        model="grok-4-1-fast",
        input=[
            {"role": "user", "content": PROMPT},
        ],
        tools=[
            {
                "type": "x_search",
                "from_date": from_date,
                "to_date": to_date,
            },
        ],
    )

    # レスポンスからテキスト部分を抽出
    for item in response.output:
        if hasattr(item, "text"):
            return item.text
        if hasattr(item, "content"):
            for block in item.content:
                if hasattr(block, "text"):
                    return block.text

    return str(response.output)


def save_summary(summary):
    """サマリーをファイルに保存する"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filename = f"ai_news_{from_date}.md"
    filepath = os.path.join(OUTPUT_DIR, filename)

    header = f"# AI ニュースサマリー - {from_date}\n\n"
    header += f"生成日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n---\n\n"

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(header + summary)

    return filepath


def main():
    print(f"=== AI ニュースサマリー ({from_date}) ===\n")
    print("Xのポストを検索中...\n")

    summary = fetch_ai_news_summary()

    print(summary)
    print("\n" + "=" * 50)

    filepath = save_summary(summary)
    print(f"\nサマリーを保存しました: {filepath}")


if __name__ == "__main__":
    main()
