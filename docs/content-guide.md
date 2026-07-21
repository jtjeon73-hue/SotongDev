# 콘텐츠 가이드

## 구조

- `lib/data/fundamentals/` … 개발 기본
- `lib/data/python/` … Python
- `lib/data/dart/`, `lib/data/flutter/`
- `lib/data/tools/`, `lib/data/practical/`, `lib/data/senior/`, `lib/data/ai/`, `lib/data/projects/`
- `lib/data/quizzes/`, `lib/data/glossary/`, `lib/data/commands/`, `lib/data/roadmaps/`

## 강의 추가

1. `tool/generate_content.py`에 토픽을 추가하거나 해당 `lessons.dart`에 `Lesson`을 추가한다.
2. 필수 필드: id, domain, title, objectives, summary, easyExplanation, theory, internals, sources, reviewedAt, tags
3. `python tool/generate_content.py` (생성기 사용 시)
4. `dart run tool/validate_content.dart`

## 메뉴

좌측 메뉴는 `lib/data/menu_catalog.dart`의 170개 항목과 그룹 접기/펼치기를 사용한다.

## 운영

- Firebase 프로젝트 ID: `sotong-dev`
- 재배포: `tool/deploy_web.ps1`
