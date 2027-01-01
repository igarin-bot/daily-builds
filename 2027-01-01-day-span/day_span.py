#!/usr/bin/env python3
"""日数のものさし — 2つの日付のあいだを数える小さなCLIツール。

使い方:
    python3 day_span.py 2027-01-01 2027-01-31
    python3 day_span.py 2027-01-31 2027-01-01 --json
"""

import argparse
import json
import re
import sys
from datetime import date

WEEKDAYS_JA = ["月", "火", "水", "木", "金", "土", "日"]  # Monday .. Sunday
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_date(text):
    """YYYY-MM-DD 形式の日付だけを受け付け、実在しない日付は弾く。"""
    if not DATE_RE.match(text):
        raise ValueError(f"日付は YYYY-MM-DD 形式で指定してください: {text!r}")
    year, month, day = (int(part) for part in text.split("-"))
    try:
        return date(year, month, day)
    except ValueError:
        raise ValueError(f"実在しない日付です: {text!r}") from None


def compute_span(start, end):
    """開始日から終了日までの日数を数える。順序が逆でも数えられる。"""
    difference = (end - start).days  # 終了が前なら負になる
    low, high = (start, end) if start <= end else (end, start)
    inclusive = (high - low).days + 1

    # 両端を含む範囲の平日（月〜金）と土日を数える。
    # 1週間ごとに数えて、残りだけ1日ずつ見る（大きな範囲でも速い）。
    full_weeks, remainder = divmod(inclusive, 7)
    weekdays = full_weeks * 5
    weekend_days = full_weeks * 2
    # 残りの日は曜日の計算だけで見る。日付そのものを進めると、
    # 終了日が 9999-12-31 のときに範囲を超えてしまうため。
    first_weekday = low.weekday()
    for offset in range(remainder):
        if (first_weekday + full_weeks * 7 + offset) % 7 < 5:
            weekdays += 1
        else:
            weekend_days += 1

    return {
        "start": start.isoformat(),
        "start_weekday": WEEKDAYS_JA[start.weekday()],
        "end": end.isoformat(),
        "end_weekday": WEEKDAYS_JA[end.weekday()],
        "difference_days": difference,
        "inclusive_days": inclusive,
        "weeks": abs(difference) // 7,
        "remaining_days": abs(difference) % 7,
        "weekdays_inclusive": weekdays,
        "weekend_days_inclusive": weekend_days,
        "reversed": end < start,
    }


def format_text(result):
    lines = [
        f"開始: {result['start']}（{result['start_weekday']}）",
        f"終了: {result['end']}（{result['end_weekday']}）",
    ]
    if result["reversed"]:
        lines.append("※ 終了日が開始日より前です。差は負の数で表示します。")
    lines += [
        f"差: {result['difference_days']} 日"
        f"（{result['weeks']} 週間と {result['remaining_days']} 日）",
        f"両端を含む日数: {result['inclusive_days']} 日",
        f"うち平日（月〜金）: {result['weekdays_inclusive']} 日",
        f"うち土日: {result['weekend_days_inclusive']} 日",
        "※ 祝日は数えていません。",
    ]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="day_span.py",
        description="2つの日付のあいだの日数、週数、平日と土日の数を数えます。",
    )
    parser.add_argument("start", help="開始日（YYYY-MM-DD）")
    parser.add_argument("end", help="終了日（YYYY-MM-DD）")
    parser.add_argument("--json", action="store_true", help="結果をJSONで出力する")
    args = parser.parse_args(argv)

    try:
        start = parse_date(args.start)
        end = parse_date(args.end)
    except ValueError as error:
        print(f"エラー: {error}", file=sys.stderr)
        return 2

    result = compute_span(start, end)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_text(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
