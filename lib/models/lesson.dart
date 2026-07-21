import 'enums.dart';

class CodeExample {
  const CodeExample({
    required this.id,
    required this.language,
    required this.code,
    required this.expectedOutput,
    this.filename,
    this.title,
    this.explanation,
    this.highlightLines = const [],
    this.versionHint,
    this.packages = const [],
    this.relatedErrors = const [],
    this.isBadExample = false,
    this.exampleType = CodeExampleType.runnable,
    this.runMethod,
    this.verifiedAt,
    this.verificationStatus = VerificationStatus.needsReview,
    this.relatedLessonId,
  });

  final String id;
  final String language;
  final String code;
  final String expectedOutput;
  final String? filename;
  final String? title;
  final String? explanation;
  final List<int> highlightLines;
  final String? versionHint;
  final List<String> packages;
  final List<String> relatedErrors;
  final bool isBadExample;
  final CodeExampleType exampleType;
  final String? runMethod;
  final String? verifiedAt;
  final VerificationStatus verificationStatus;
  final String? relatedLessonId;

  bool get isRunnable =>
      exampleType == CodeExampleType.runnable &&
      !isBadExample &&
      verificationStatus != VerificationStatus.skippedUnsafe;
}

class SourceRef {
  const SourceRef({required this.name, required this.url, this.version});

  final String name;
  final String url;
  final String? version;
}

class Lesson {
  const Lesson({
    required this.id,
    required this.domain,
    required this.course,
    required this.chapter,
    required this.section,
    required this.title,
    required this.difficulty,
    required this.careerLevel,
    required this.importance,
    required this.estimatedMinutes,
    required this.prerequisites,
    required this.objectives,
    required this.summary,
    required this.easyExplanation,
    required this.theory,
    required this.internals,
    required this.codeExamples,
    required this.badExamples,
    required this.improvedExamples,
    required this.practicalCases,
    required this.commonMistakes,
    required this.debugTips,
    required this.performanceNotes,
    required this.securityNotes,
    required this.interviewQuestions,
    required this.relatedLessonIds,
    required this.relatedTermIds,
    required this.relatedToolIds,
    required this.sources,
    required this.reviewedAt,
    required this.reviewStatus,
    required this.tags,
    this.quizIds = const [],
  });

  final String id;
  final ContentDomain domain;
  final String course;
  final String chapter;
  final String section;
  final String title;
  final Difficulty difficulty;
  final CareerLevel careerLevel;
  final Importance importance;
  final int estimatedMinutes;
  final List<String> prerequisites;
  final List<String> objectives;
  final String summary;
  final String easyExplanation;
  final String theory;
  final String internals;
  final List<CodeExample> codeExamples;
  final List<CodeExample> badExamples;
  final List<CodeExample> improvedExamples;
  final List<String> practicalCases;
  final List<String> commonMistakes;
  final List<String> debugTips;
  final List<String> performanceNotes;
  final List<String> securityNotes;
  final List<String> interviewQuestions;
  final List<String> relatedLessonIds;
  final List<String> relatedTermIds;
  final List<String> relatedToolIds;
  final List<SourceRef> sources;
  final String reviewedAt;
  final ReviewStatus reviewStatus;
  final List<String> tags;
  final List<String> quizIds;

  bool get hasCode =>
      codeExamples.isNotEmpty ||
      badExamples.isNotEmpty ||
      improvedExamples.isNotEmpty;
}
