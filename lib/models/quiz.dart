import 'enums.dart';

class QuizQuestion {
  const QuizQuestion({
    required this.id,
    required this.domain,
    required this.difficulty,
    required this.careerLevel,
    required this.type,
    required this.question,
    required this.choices,
    required this.correctIndex,
    required this.explanation,
    required this.wrongReasons,
    required this.relatedLessonIds,
    required this.relatedTermIds,
    required this.tags,
  });

  final String id;
  final ContentDomain domain;
  final Difficulty difficulty;
  final CareerLevel careerLevel;
  final QuizType type;
  final String question;
  final List<String> choices;
  final int correctIndex;
  final String explanation;
  final List<String> wrongReasons;
  final List<String> relatedLessonIds;
  final List<String> relatedTermIds;
  final List<String> tags;

  bool get isValidAnswer =>
      correctIndex >= 0 && correctIndex < choices.length && choices.length >= 2;
}
