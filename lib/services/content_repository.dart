import '../data/catalog.dart';
import '../models/enums.dart';
import '../models/glossary.dart';
import '../models/lesson.dart';
import '../models/quiz.dart';
import '../models/roadmap.dart';
import 'search_service.dart';

/// Singleton access to all learning content.
class ContentRepository {
  ContentRepository._();

  static final ContentRepository instance = ContentRepository._();

  List<Lesson> get lessons => allLessons;
  List<QuizQuestion> get quizzes => allQuizzes;
  List<GlossaryTerm> get terms => allTerms;
  List<CommandShortcut> get commands => allCommands;
  List<LearningRoadmap> get roadmaps => allRoadmaps;

  Lesson? lessonById(String id) {
    for (final lesson in lessons) {
      if (lesson.id == id) return lesson;
    }
    return null;
  }

  QuizQuestion? quizById(String id) {
    for (final quiz in quizzes) {
      if (quiz.id == id) return quiz;
    }
    return null;
  }

  GlossaryTerm? termById(String id) {
    for (final term in terms) {
      if (term.id == id) return term;
    }
    return null;
  }

  LearningRoadmap? roadmapById(String id) {
    for (final roadmap in roadmaps) {
      if (roadmap.id == id) return roadmap;
    }
    return null;
  }

  List<Lesson> lessonsByDomain(ContentDomain domain) {
    return lessons.where((l) => l.domain == domain).toList();
  }

  List<Lesson> lessonsByMenuPrefix(String prefix) {
    return lessons.where((l) => l.id.startsWith(prefix)).toList();
  }

  List<Lesson> searchLessons(String query) {
    if (query.trim().isEmpty) return lessons;
    return searchAll(lessons, quizzes, terms, query)
        .where((r) => r.kind == 'lesson')
        .map((r) => lessonById(r.id))
        .whereType<Lesson>()
        .toList();
  }

  List<SearchResult> searchAllResults(String query) {
    return searchAll(lessons, quizzes, terms, query);
  }

  List<QuizQuestion> searchQuizzes(String query) {
    if (query.trim().isEmpty) return quizzes;
    final q = query.toLowerCase();
    return quizzes.where((quiz) {
      return quiz.question.toLowerCase().contains(q) ||
          quiz.explanation.toLowerCase().contains(q) ||
          quiz.tags.any((t) => t.toLowerCase().contains(q));
    }).toList();
  }

  List<GlossaryTerm> searchTerms(String query) {
    if (query.trim().isEmpty) return terms;
    final q = query.toLowerCase();
    return terms.where((term) {
      return term.term.toLowerCase().contains(q) ||
          term.definition.toLowerCase().contains(q);
    }).toList();
  }

  Lesson? tipLessonForDay(DateTime day) {
    if (lessons.isEmpty) return null;
    return lessons[day.day % lessons.length];
  }

  GlossaryTerm? tipTermForDay(DateTime day) {
    if (terms.isEmpty) return null;
    return terms[day.day % terms.length];
  }

  CommandShortcut? tipCommandForDay(DateTime day) {
    if (commands.isEmpty) return null;
    return commands[day.day % commands.length];
  }
}
