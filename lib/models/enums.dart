enum Difficulty {
  beginner('입문'),
  basic('기초'),
  practical('실무'),
  intermediate('중급'),
  advanced('고급'),
  senior('5년 이상'),
  architect('아키텍트'),
  aiUsage('AI 활용'),
  mustKnow('반드시 알아야 함');

  const Difficulty(this.label);
  final String label;

  static Difficulty fromLabel(String label) {
    return Difficulty.values.firstWhere(
      (e) => e.label == label || e.name == label,
      orElse: () => Difficulty.basic,
    );
  }
}

enum CareerLevel {
  starter('입문'),
  junior('주니어'),
  mid('중급'),
  senior('시니어'),
  lead('리더'),
  architect('아키텍트');

  const CareerLevel(this.label);
  final String label;
}

enum ContentDomain {
  fundamentals('개발 기본지식'),
  python('Python'),
  dart('Dart'),
  flutter('Flutter'),
  tools('개발도구'),
  practical('실무 개발'),
  senior('5년 이상'),
  ai('AI 시대'),
  projects('프로젝트·실습'),
  resources('자료·관리'),
  learning('시작·학습관리');

  const ContentDomain(this.label);
  final String label;
}

enum Importance {
  low('낮음'),
  medium('보통'),
  high('높음'),
  critical('필수');

  const Importance(this.label);
  final String label;
}

enum ReviewStatus {
  verified('최신 확인'),
  needsReview('재검토 필요'),
  draft('초안');

  const ReviewStatus(this.label);
  final String label;
}

enum QuizType {
  concept('개념 확인'),
  codeResult('코드 결과 예측'),
  findBug('오류 찾기'),
  improve('코드 개선'),
  debug('디버깅'),
  design('설계 선택'),
  performance('성능 판단'),
  security('보안 판단'),
  aiVerify('AI 결과 검증'),
  situation('실무 상황판단');

  const QuizType(this.label);
  final String label;
}
