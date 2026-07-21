import '../models/enums.dart';
import '../models/glossary.dart';
import '../models/lesson.dart';
import '../models/quiz.dart';

class SearchResult {
  const SearchResult({
    required this.kind,
    required this.id,
    required this.title,
    required this.subtitle,
    required this.snippet,
    required this.score,
    this.domain,
    this.difficulty,
    this.careerLevel,
    this.reviewStatus,
    this.lessonId,
  });

  final String kind; // lesson, quiz, term, command
  final String id;
  final String title;
  final String subtitle;
  final String snippet;
  final int score;
  final ContentDomain? domain;
  final Difficulty? difficulty;
  final CareerLevel? careerLevel;
  final ReviewStatus? reviewStatus;
  final String? lessonId;
}

/// Search aliases: Korean <-> English
const _searchAliases = <String, List<String>>{
  '비동기': ['async', 'asynchronous', 'await'],
  'async': ['비동기', 'asynchronous'],
  '의존성 주입': ['dependency injection', 'di', 'ioc'],
  'dependency injection': ['의존성 주입', 'di'],
  '생성형 ai': ['generative ai', 'llm', 'genai'],
  'generative ai': ['생성형 ai', 'llm'],
  'rag': ['retrieval augmented generation', '검색 증강'],
  'null safety': ['널 안전', 'nullable'],
  'circuit breaker': ['서킷 브레이커', '차단기'],
  'idempotency': ['멱등성', 'idempotent'],
  'observability': ['관측 가능성', 'otel'],
  'prompt injection': ['프롬프트 인젝션'],
  'tool calling': ['function calling', '도구 호출'],
  'embedding': ['임베딩', 'vector'],
  'guardrail': ['가드레일', '출력 필터'],
};

List<String> expandQueryTerms(String query) {
  final q = query.toLowerCase().trim();
  final terms = <String>{q};
  for (final entry in _searchAliases.entries) {
    if (q.contains(entry.key) || entry.key.contains(q)) {
      terms.addAll(entry.value);
      terms.add(entry.key);
    }
    for (final alias in entry.value) {
      if (q.contains(alias) || alias.contains(q)) {
        terms.add(entry.key);
        terms.addAll(entry.value);
      }
    }
  }
  return terms.toList();
}

int _scoreMatch(String haystack, String query, List<String> expanded) {
  final h = haystack.toLowerCase();
  var score = 0;
  if (h == query) return 100;
  if (h.startsWith(query)) score += 80;
  if (h.contains(query)) score += 50;
  for (final t in expanded) {
    if (t != query && h.contains(t)) score += 30;
  }
  return score;
}

String _snippet(String text, String query, List<String> expanded) {
  final lower = text.toLowerCase();
  var idx = lower.indexOf(query);
  if (idx < 0) {
    for (final t in expanded) {
      idx = lower.indexOf(t);
      if (idx >= 0) break;
    }
  }
  if (idx < 0) return text.length > 120 ? '${text.substring(0, 120)}…' : text;
  final start = idx > 40 ? idx - 40 : 0;
  final end = (idx + 80).clamp(0, text.length);
  final slice = text.substring(start, end);
  return start > 0 ? '…$slice' : '$slice…';
}

List<SearchResult> searchAll(
  List<Lesson> lessons,
  List<QuizQuestion> quizzes,
  List<GlossaryTerm> terms,
  String query,
) {
  if (query.trim().isEmpty) return [];
  final q = query.toLowerCase().trim();
  final expanded = expandQueryTerms(q);
  final results = <SearchResult>[];

  for (final l in lessons) {
    final fields = <(String, int)>[
      (l.title, 100),
      (l.summary, 60),
      (l.theory, 30),
      (l.easyExplanation, 25),
      (l.tags.join(' '), 40),
    ];
    for (final c in [
      ...l.codeExamples,
      ...l.badExamples,
      ...l.improvedExamples,
    ]) {
      fields.add((c.code, 20));
      fields.add((c.expectedOutput, 15));
    }
    var best = 0;
    String? matchField;
    for (final (text, weight) in fields) {
      final s = _scoreMatch(text, q, expanded);
      if (s > 0) {
        final weighted = (s * weight / 100).round();
        if (weighted > best) {
          best = weighted;
          matchField = text;
        }
      }
    }
    if (best > 0) {
      results.add(
        SearchResult(
          kind: 'lesson',
          id: l.id,
          title: l.title,
          subtitle: '${l.domain.label} · ${l.difficulty.label}',
          snippet: _snippet(matchField ?? l.summary, q, expanded),
          score: best,
          domain: l.domain,
          difficulty: l.difficulty,
          careerLevel: l.careerLevel,
          reviewStatus: l.reviewStatus,
          lessonId: l.id,
        ),
      );
    }
  }

  for (final quiz in quizzes) {
    final s = _scoreMatch(
      '${quiz.question} ${quiz.tags.join(" ")}',
      q,
      expanded,
    );
    if (s > 0) {
      results.add(
        SearchResult(
          kind: 'quiz',
          id: quiz.id,
          title: quiz.question,
          subtitle: '${quiz.domain.label} · ${quiz.type.label}',
          snippet: _snippet(quiz.question, q, expanded),
          score: s,
          domain: quiz.domain,
          difficulty: quiz.difficulty,
          careerLevel: quiz.careerLevel,
        ),
      );
    }
  }

  for (final term in terms) {
    final s = _scoreMatch(
      '${term.term} ${term.definition} ${term.tags.join(" ")}',
      q,
      expanded,
    );
    if (s > 0) {
      results.add(
        SearchResult(
          kind: 'term',
          id: term.id,
          title: term.term,
          subtitle: term.domain.label,
          snippet: _snippet(term.definition, q, expanded),
          score: s,
          domain: term.domain,
        ),
      );
    }
  }

  results.sort((a, b) => b.score.compareTo(a.score));
  return results;
}
