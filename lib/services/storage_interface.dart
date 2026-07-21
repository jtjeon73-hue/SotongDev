import '../models/enums.dart';

/// Abstract storage for learning progress and user data.
abstract class LearningStorage {
  Future<void> init();

  // Progress
  Future<Map<String, bool>> loadProgress();
  Future<void> saveProgress(Map<String, bool> progress);
  Future<void> setLessonComplete(String lessonId, bool complete);

  // Bookmarks
  Future<Set<String>> loadBookmarks();
  Future<void> saveBookmarks(Set<String> bookmarks);
  Future<void> toggleBookmark(String id, bool bookmarked);

  // Notes
  Future<Map<String, String>> loadNotes();
  Future<void> saveNote(String lessonId, String note);
  Future<void> deleteNote(String lessonId);

  // Quiz results
  Future<Map<String, QuizResultRecord>> loadQuizResults();
  Future<void> saveQuizResult(String quizId, QuizResultRecord result);

  // Recent lessons
  Future<List<String>> loadRecentLessons();
  Future<void> pushRecentLesson(String lessonId);

  // Study time (minutes per day key: yyyy-MM-dd)
  Future<Map<String, int>> loadStudyMinutes();
  Future<void> addStudyMinutes(String dateKey, int minutes);

  // Settings
  Future<AppSettings> loadSettings();
  Future<void> saveSettings(AppSettings settings);
}

class QuizResultRecord {
  const QuizResultRecord({
    required this.quizId,
    required this.correct,
    required this.selectedIndex,
    required this.answeredAt,
  });

  final String quizId;
  final bool correct;
  final int selectedIndex;
  final DateTime answeredAt;

  Map<String, dynamic> toJson() => {
    'quizId': quizId,
    'correct': correct,
    'selectedIndex': selectedIndex,
    'answeredAt': answeredAt.toIso8601String(),
  };

  factory QuizResultRecord.fromJson(Map<String, dynamic> json) {
    return QuizResultRecord(
      quizId: json['quizId'] as String,
      correct: json['correct'] as bool,
      selectedIndex: json['selectedIndex'] as int,
      answeredAt: DateTime.parse(json['answeredAt'] as String),
    );
  }
}

class AppSettings {
  const AppSettings({
    this.sidebarCollapsed = false,
    this.dailyGoalMinutes = 30,
    this.showTips = true,
    this.preferredDomain,
  });

  final bool sidebarCollapsed;
  final int dailyGoalMinutes;
  final bool showTips;
  final ContentDomain? preferredDomain;

  AppSettings copyWith({
    bool? sidebarCollapsed,
    int? dailyGoalMinutes,
    bool? showTips,
    ContentDomain? preferredDomain,
  }) {
    return AppSettings(
      sidebarCollapsed: sidebarCollapsed ?? this.sidebarCollapsed,
      dailyGoalMinutes: dailyGoalMinutes ?? this.dailyGoalMinutes,
      showTips: showTips ?? this.showTips,
      preferredDomain: preferredDomain ?? this.preferredDomain,
    );
  }

  Map<String, dynamic> toJson() => {
    'sidebarCollapsed': sidebarCollapsed,
    'dailyGoalMinutes': dailyGoalMinutes,
    'showTips': showTips,
    'preferredDomain': preferredDomain?.name,
  };

  factory AppSettings.fromJson(Map<String, dynamic> json) {
    final domainName = json['preferredDomain'] as String?;
    return AppSettings(
      sidebarCollapsed: json['sidebarCollapsed'] as bool? ?? false,
      dailyGoalMinutes: json['dailyGoalMinutes'] as int? ?? 30,
      showTips: json['showTips'] as bool? ?? true,
      preferredDomain: domainName == null
          ? null
          : ContentDomain.values.firstWhere(
              (d) => d.name == domainName,
              orElse: () => ContentDomain.learning,
            ),
    );
  }
}
