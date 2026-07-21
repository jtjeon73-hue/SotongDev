import 'package:flutter/foundation.dart';
import 'package:intl/intl.dart';

import '../models/enums.dart';
import '../models/lesson.dart';
import '../models/quiz.dart';
import '../services/content_repository.dart';
import '../services/storage_interface.dart';

class AppState extends ChangeNotifier {
  AppState(this._storage);

  final LearningStorage _storage;
  final ContentRepository _repo = ContentRepository.instance;

  String searchQuery = '';
  String? selectedLessonId;
  bool sidebarCollapsed = false;

  Map<String, bool> progress = {};
  Set<String> bookmarks = {};
  Map<String, String> notes = {};
  Map<String, QuizResultRecord> quizResults = {};
  List<String> recentLessons = [];
  Map<String, int> studyMinutes = {};
  AppSettings settings = const AppSettings();

  bool _loaded = false;
  bool get isLoaded => _loaded;

  Future<void> load() async {
    progress = await _storage.loadProgress();
    bookmarks = await _storage.loadBookmarks();
    notes = await _storage.loadNotes();
    quizResults = await _storage.loadQuizResults();
    recentLessons = await _storage.loadRecentLessons();
    studyMinutes = await _storage.loadStudyMinutes();
    settings = await _storage.loadSettings();
    sidebarCollapsed = settings.sidebarCollapsed;
    _loaded = true;
    notifyListeners();
  }

  void setSearchQuery(String query) {
    searchQuery = query;
    notifyListeners();
  }

  void selectLesson(String? lessonId) {
    selectedLessonId = lessonId;
    notifyListeners();
  }

  Future<void> toggleSidebarCollapsed() async {
    sidebarCollapsed = !sidebarCollapsed;
    settings = settings.copyWith(sidebarCollapsed: sidebarCollapsed);
    await _storage.saveSettings(settings);
    notifyListeners();
  }

  Future<void> markComplete(String lessonId, {bool complete = true}) async {
    await _storage.setLessonComplete(lessonId, complete);
    progress = await _storage.loadProgress();
    if (complete) {
      await recordRecent(lessonId);
      await addStudyTime(5);
    }
    notifyListeners();
  }

  Future<void> toggleBookmark(String id) async {
    final isBookmarked = bookmarks.contains(id);
    await _storage.toggleBookmark(id, !isBookmarked);
    bookmarks = await _storage.loadBookmarks();
    notifyListeners();
  }

  Future<void> recordQuiz(
    String quizId,
    int selectedIndex,
    bool correct,
  ) async {
    final record = QuizResultRecord(
      quizId: quizId,
      correct: correct,
      selectedIndex: selectedIndex,
      answeredAt: DateTime.now(),
    );
    await _storage.saveQuizResult(quizId, record);
    quizResults = await _storage.loadQuizResults();
    notifyListeners();
  }

  Future<void> recordRecent(String lessonId) async {
    await _storage.pushRecentLesson(lessonId);
    recentLessons = await _storage.loadRecentLessons();
    notifyListeners();
  }

  Future<void> addStudyTime(int minutes, [DateTime? day]) async {
    final date = day ?? DateTime.now();
    final key = DateFormat('yyyy-MM-dd').format(date);
    await _storage.addStudyMinutes(key, minutes);
    studyMinutes = await _storage.loadStudyMinutes();
    notifyListeners();
  }

  Future<void> updateSettings(AppSettings newSettings) async {
    settings = newSettings;
    sidebarCollapsed = newSettings.sidebarCollapsed;
    await _storage.saveSettings(settings);
    notifyListeners();
  }

  bool isLessonComplete(String lessonId) => progress[lessonId] == true;

  bool isBookmarked(String id) => bookmarks.contains(id);

  List<String> get wrongQuizIds => quizResults.entries
      .where((e) => !e.value.correct)
      .map((e) => e.key)
      .toList();

  List<Lesson> get recentLessonObjects {
    return recentLessons.map(_repo.lessonById).whereType<Lesson>().toList();
  }

  List<Lesson> get bookmarkedLessons {
    return bookmarks.map(_repo.lessonById).whereType<Lesson>().toList();
  }

  List<QuizQuestion> get wrongQuizzes {
    return wrongQuizIds.map(_repo.quizById).whereType<QuizQuestion>().toList();
  }

  double get overallProgressPercent {
    final total = _repo.lessons.length;
    if (total == 0) return 0;
    final completed = progress.values.where((v) => v).length;
    return completed / total * 100;
  }

  Map<ContentDomain, double> get domainProgress {
    final map = <ContentDomain, double>{};
    for (final domain in ContentDomain.values) {
      final domainLessons = _repo.lessonsByDomain(domain);
      if (domainLessons.isEmpty) {
        map[domain] = 0;
        continue;
      }
      final done = domainLessons.where((l) => isLessonComplete(l.id)).length;
      map[domain] = done / domainLessons.length * 100;
    }
    return map;
  }

  int get todayStudyMinutes {
    final key = DateFormat('yyyy-MM-dd').format(DateTime.now());
    return studyMinutes[key] ?? 0;
  }

  int get weeklyStudyMinutes {
    final now = DateTime.now();
    var total = 0;
    for (var i = 0; i < 7; i++) {
      final day = now.subtract(Duration(days: i));
      final key = DateFormat('yyyy-MM-dd').format(day);
      total += studyMinutes[key] ?? 0;
    }
    return total;
  }

  Lesson? get continueLesson {
    for (final id in recentLessons) {
      final lesson = _repo.lessonById(id);
      if (lesson != null && !isLessonComplete(id)) return lesson;
    }
    return _repo.lessons.isNotEmpty ? _repo.lessons.first : null;
  }

  List<Lesson> get reviewSuggestions {
    return _repo.lessons.where((l) => !isLessonComplete(l.id)).take(6).toList();
  }
}
