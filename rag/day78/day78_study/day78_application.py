# day78_application.py
# 주제:[Application | 지역 행사 정보 갱신 시스템]

# 주제: 지역 문화 행사 일정 (본 실습과 다른 데이터·갱신 정책)

# 목표: 행사 JSON의 항목 변경을 ID 단위로 탐지하고 변경 보고서를 작성합니다.

# 조건:
# data/events_previous.json과 events_current.json을 비교하세요.
# id 기준 신규·변경·삭제 행사 목록을 만드세요.
# 같은 ID에서 내용이 달라진 경우만 변경으로 분류하세요.
# output/event_changes.json에 항목별 목록과 건수를 저장하세요.
# JSON 저장 시 한글이 그대로 표시되도록 하세요.

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PREVIOUS_PATH = ROOT / 'data' / 'events_previous.json'
CURRENT_PATH = ROOT / 'data' / 'events_current.json'
REPORT_PATH = ROOT / 'output' / 'event_changes.json'

def load_events(path):
    with path.open(encoding='utf-8') as file:
        events = json.load(file)

    if not isinstance(events, list):
        raise ValueError(f'행사 데이터가 배열 형태가 아님: {path.name}')

    events_by_id = {}

    for event in events:
        if not isinstance(event, dict) or 'id' not in event:
            raise ValueError(f'id가 없는 행사 항목이 있음: {path.name}')

        event_id = str(event['id'])

        if event_id in events_by_id:
            raise ValueError(f'중복된 행사 id가 있음: {event_id}')

        events_by_id[event_id] = event

    return events_by_id


def compare_events(previous, current):
    added = []
    changed = []
    deleted = []

    for event_id, current_event in current.items():
        if event_id not in previous:
            added.append(current_event)
        elif previous[event_id] != current_event:
            changed.append({
                'id': event_id,
                'previous': previous[event_id],
                'current': current_event
            })

    for event_id, previous_event in previous.items():
        if event_id not in current:
            deleted.append(previous_event)

    return {
        'counts': {
            'added': len(added),
            'changed': len(changed),
            'deleted': len(deleted)
        },
        'added': added,
        'changed': changed,
        'deleted': deleted
    }


def save_report(report):
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with REPORT_PATH.open('w', encoding='utf-8') as file:
        json.dump(report, file, ensure_ascii=False, indent=2)


def main():
    try:
        previous = load_events(PREVIOUS_PATH)
        current = load_events(CURRENT_PATH)
        report = compare_events(previous, current)
        save_report(report)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f'처리 중단: {error}')
        return

    print(f"신규 행사: {report['counts']['added']}건")
    print(f"변경 행사: {report['counts']['changed']}건")
    print(f"삭제 행사: {report['counts']['deleted']}건")
    print(f'보고서 저장: {REPORT_PATH}')


if __name__ == '__main__':
    main()