# SotongDev

개발자·프로그래머 전문 학습 플랫폼

## 운영 URL

- **https://sotong-dev.web.app**
- (동일) https://sotong-dev.firebaseapp.com

## 소개

SotongDev는 초보부터 5년 이상 실무·아키텍트·AI 활용까지 체계적으로 학습할 수 있는 Flutter Web 교육 사이트입니다.

- 사이트명: **SotongDev**
- 부제: 개발자·프로그래머 전문 학습 플랫폼
- GitHub: https://github.com/jtjeon73-hue/SotongDev
- Firebase 프로젝트 ID: `sotong-dev`
- Firebase 표시명: SotongDev

## 로컬 실행

```bash
flutter pub get
flutter run -d chrome
```

## 검사·빌드

```bash
dart format .
dart run tool/validate_content.dart
flutter analyze
flutter test
flutter build web --release
```

## 재배포 (Windows)

```powershell
./tool/deploy_web.ps1
```

## 문서

- [콘텐츠 가이드](docs/content-guide.md)
- [코드 예제 가이드](docs/code-example-guide.md)
- [퀴즈 작성 가이드](docs/question-authoring-guide.md)
- [출처 정책](docs/source-policy.md)
- [AI 콘텐츠 정책](docs/ai-content-policy.md)

## 기술 스택

- Flutter Web / Dart 3.12+
- go_router, provider, shared_preferences
- Firebase Hosting (Spark)
