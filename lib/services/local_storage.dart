import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

import 'storage_interface.dart';

class LocalStorage implements LearningStorage {
  LocalStorage(this._prefs);

  final SharedPreferences _prefs;

  static const _progressKey = 'progress';
  static const _bookmarksKey = 'bookmarks';
  static const _notesKey = 'notes';
  static const _quizResultsKey = 'quiz_results';
  static const _recentKey = 'recent_lessons';
  static const _studyKey = 'study_minutes';
  static const _settingsKey = 'settings';

  static Future<LocalStorage> create() async {
    final prefs = await SharedPreferences.getInstance();
    final storage = LocalStorage(prefs);
    await storage.init();
    return storage;
  }

  @override
  Future<void> init() async {}

  @override
  Future<Map<String, bool>> loadProgress() async {
    final raw = _prefs.getString(_progressKey);
    if (raw == null) return {};
    final decoded = jsonDecode(raw) as Map<String, dynamic>;
    return decoded.map((k, v) => MapEntry(k, v as bool));
  }

  @override
  Future<void> saveProgress(Map<String, bool> progress) async {
    await _prefs.setString(_progressKey, jsonEncode(progress));
  }

  @override
  Future<void> setLessonComplete(String lessonId, bool complete) async {
    final progress = await loadProgress();
    if (complete) {
      progress[lessonId] = true;
    } else {
      progress.remove(lessonId);
    }
    await saveProgress(progress);
  }

  @override
  Future<Set<String>> loadBookmarks() async {
    return _prefs.getStringList(_bookmarksKey)?.toSet() ?? {};
  }

  @override
  Future<void> saveBookmarks(Set<String> bookmarks) async {
    await _prefs.setStringList(_bookmarksKey, bookmarks.toList());
  }

  @override
  Future<void> toggleBookmark(String id, bool bookmarked) async {
    final bookmarks = await loadBookmarks();
    if (bookmarked) {
      bookmarks.add(id);
    } else {
      bookmarks.remove(id);
    }
    await saveBookmarks(bookmarks);
  }

  @override
  Future<Map<String, String>> loadNotes() async {
    final raw = _prefs.getString(_notesKey);
    if (raw == null) return {};
    final decoded = jsonDecode(raw) as Map<String, dynamic>;
    return decoded.map((k, v) => MapEntry(k, v as String));
  }

  @override
  Future<void> saveNote(String lessonId, String note) async {
    final notes = await loadNotes();
    notes[lessonId] = note;
    await _prefs.setString(_notesKey, jsonEncode(notes));
  }

  @override
  Future<void> deleteNote(String lessonId) async {
    final notes = await loadNotes();
    notes.remove(lessonId);
    await _prefs.setString(_notesKey, jsonEncode(notes));
  }

  @override
  Future<Map<String, QuizResultRecord>> loadQuizResults() async {
    final raw = _prefs.getString(_quizResultsKey);
    if (raw == null) return {};
    final decoded = jsonDecode(raw) as Map<String, dynamic>;
    return decoded.map(
      (k, v) =>
          MapEntry(k, QuizResultRecord.fromJson(v as Map<String, dynamic>)),
    );
  }

  @override
  Future<void> saveQuizResult(String quizId, QuizResultRecord result) async {
    final results = await loadQuizResults();
    results[quizId] = result;
    final encoded = results.map((k, v) => MapEntry(k, v.toJson()));
    await _prefs.setString(_quizResultsKey, jsonEncode(encoded));
  }

  @override
  Future<List<String>> loadRecentLessons() async {
    return _prefs.getStringList(_recentKey) ?? [];
  }

  @override
  Future<void> pushRecentLesson(String lessonId) async {
    final recent = await loadRecentLessons();
    recent.remove(lessonId);
    recent.insert(0, lessonId);
    if (recent.length > 20) {
      recent.removeRange(20, recent.length);
    }
    await _prefs.setStringList(_recentKey, recent);
  }

  @override
  Future<Map<String, int>> loadStudyMinutes() async {
    final raw = _prefs.getString(_studyKey);
    if (raw == null) return {};
    final decoded = jsonDecode(raw) as Map<String, dynamic>;
    return decoded.map((k, v) => MapEntry(k, v as int));
  }

  @override
  Future<void> addStudyMinutes(String dateKey, int minutes) async {
    final study = await loadStudyMinutes();
    study[dateKey] = (study[dateKey] ?? 0) + minutes;
    await _prefs.setString(_studyKey, jsonEncode(study));
  }

  @override
  Future<AppSettings> loadSettings() async {
    final raw = _prefs.getString(_settingsKey);
    if (raw == null) return const AppSettings();
    return AppSettings.fromJson(jsonDecode(raw) as Map<String, dynamic>);
  }

  @override
  Future<void> saveSettings(AppSettings settings) async {
    await _prefs.setString(_settingsKey, jsonEncode(settings.toJson()));
  }
}
