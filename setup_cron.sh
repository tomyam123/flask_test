#!/bin/bash
# 毎朝7時にAIニュースサマリーを実行するcronジョブをセットアップするスクリプト

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON_PATH="${PYTHON_PATH:-python3}"
CRON_SCHEDULE="0 7 * * *"

CRON_JOB="$CRON_SCHEDULE cd $SCRIPT_DIR && $PYTHON_PATH daily_ai_news.py >> $SCRIPT_DIR/cron.log 2>&1"

# 既存のcronジョブを確認
if crontab -l 2>/dev/null | grep -q "daily_ai_news.py"; then
    echo "既存のcronジョブを更新します..."
    crontab -l 2>/dev/null | grep -v "daily_ai_news.py" | { cat; echo "$CRON_JOB"; } | crontab -
else
    echo "新しいcronジョブを追加します..."
    (crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -
fi

echo "セットアップ完了！"
echo "  スケジュール: 毎日 7:00 AM"
echo "  スクリプト: $SCRIPT_DIR/daily_ai_news.py"
echo "  ログ: $SCRIPT_DIR/cron.log"
echo ""
echo "現在のcronジョブ一覧:"
crontab -l 2>/dev/null | grep "daily_ai_news"
