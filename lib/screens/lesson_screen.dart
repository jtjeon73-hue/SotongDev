import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';

import '../providers/app_state.dart';
import '../models/lesson.dart';
import '../services/content_repository.dart';
import '../theme/app_theme.dart';
import '../theme/responsive.dart';
import '../widgets/code_block.dart';
import '../widgets/difficulty_badge.dart';
import '../widgets/section_card.dart';
import '../widgets/structured_lesson_text.dart';

class LessonScreen extends StatelessWidget {
  const LessonScreen({super.key, required this.lessonId});

  final String lessonId;

  @override
  Widget build(BuildContext context) {
    final lesson = ContentRepository.instance.lessonById(lessonId);
    final appState = context.watch<AppState>();

    if (lesson == null) {
      return const Center(
        child: EmptyContentPlaceholder(
          message: '레슨을 찾을 수 없습니다.\n콘텐츠가 곧 등록됩니다.',
          icon: Icons.school_outlined,
        ),
      );
    }

    final complete = appState.isLessonComplete(lesson.id);
    final bookmarked = appState.isBookmarked(lesson.id);
    final isMobile = Breakpoints.isMobile(context);
    final adjacent = _adjacentLessons(lesson);

    return PageScroll(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    CompactTitle(
                      lesson.title,
                      maxLines: isMobile ? 2 : 3,
                      style: Theme.of(context).textTheme.headlineMedium
                          ?.copyWith(fontSize: isMobile ? 22 : null),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      '${lesson.course} · ${lesson.chapter} · ${lesson.section}',
                      maxLines: isMobile ? 2 : 3,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: AppColors.textSecondary,
                      ),
                    ),
                  ],
                ),
              ),
              DifficultyBadge(difficulty: lesson.difficulty),
            ],
          ),
          const SizedBox(height: 12),
          Wrap(
            spacing: 8,
            runSpacing: 4,
            children: [
              Chip(label: Text(lesson.domain.label)),
              Chip(label: Text('${lesson.estimatedMinutes}분')),
              Chip(label: Text(lesson.importance.label)),
            ],
          ),
          const SizedBox(height: 16),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              FilledButton.icon(
                onPressed: () =>
                    appState.markComplete(lesson.id, complete: !complete),
                icon: Icon(
                  complete ? Icons.check_circle : Icons.check_circle_outline,
                ),
                label: Text(complete ? '완료됨' : '완료 표시'),
              ),
              OutlinedButton.icon(
                onPressed: () => appState.toggleBookmark(lesson.id),
                icon: Icon(bookmarked ? Icons.bookmark : Icons.bookmark_border),
                label: const Text('북마크'),
              ),
              if (lesson.quizIds.isNotEmpty)
                OutlinedButton(
                  onPressed: () => context.go('/quiz/${lesson.quizIds.first}'),
                  child: const Text('퀴즈 풀기'),
                ),
            ],
          ),
          const SizedBox(height: 24),
          SectionCard(
            title: '학습 목표',
            icon: Icons.flag_outlined,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: lesson.objectives
                  .map(
                    (o) => Padding(
                      padding: const EdgeInsets.only(bottom: 6),
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Icon(
                            Icons.check,
                            size: 16,
                            color: AppColors.teal,
                          ),
                          const SizedBox(width: 8),
                          Expanded(child: Text(o)),
                        ],
                      ),
                    ),
                  )
                  .toList(),
            ),
          ),
          const SizedBox(height: 16),
          SectionCard(
            title: '핵심 개념',
            icon: Icons.lightbulb_outline,
            child: LessonHighlightBox(
              title: '한 줄 요약',
              child: Text(lesson.summary),
            ),
          ),
          const SizedBox(height: 16),
          SectionCard(
            title: '쉬운 설명',
            icon: Icons.chat_bubble_outline,
            child: StructuredLessonText(lesson.easyExplanation),
          ),
          const SizedBox(height: 16),
          SectionCard(
            title: '이론',
            icon: Icons.menu_book,
            child: StructuredLessonText(lesson.theory),
          ),
          if (lesson.internals.isNotEmpty) ...[
            const SizedBox(height: 16),
            SectionCard(
              title: '내부 동작',
              icon: Icons.settings_suggest_outlined,
              child: StructuredLessonText(lesson.internals),
            ),
          ],
          if (lesson.codeExamples.isNotEmpty) ...[
            const SizedBox(height: 16),
            SectionCard(
              title: '코드 예제',
              icon: Icons.code,
              child: Column(
                children: lesson.codeExamples
                    .map(
                      (e) => Padding(
                        padding: const EdgeInsets.only(bottom: 12),
                        child: CodeBlock(example: e),
                      ),
                    )
                    .toList(),
              ),
            ),
          ],
          if (lesson.badExamples.isNotEmpty) ...[
            const SizedBox(height: 16),
            SectionCard(
              title: '잘못된 예',
              icon: Icons.warning_amber,
              child: Column(
                children: lesson.badExamples
                    .map(
                      (e) => Padding(
                        padding: const EdgeInsets.only(bottom: 12),
                        child: CodeBlock(example: e),
                      ),
                    )
                    .toList(),
              ),
            ),
          ],
          if (lesson.improvedExamples.isNotEmpty) ...[
            const SizedBox(height: 16),
            SectionCard(
              title: '개선된 예',
              icon: Icons.auto_fix_high,
              child: Column(
                children: lesson.improvedExamples
                    .map(
                      (e) => Padding(
                        padding: const EdgeInsets.only(bottom: 12),
                        child: CodeBlock(example: e),
                      ),
                    )
                    .toList(),
              ),
            ),
          ],
          if (lesson.practicalCases.isNotEmpty)
            _BulletSection('실무 사례', lesson.practicalCases, Icons.work_outline),
          if (lesson.commonMistakes.isNotEmpty)
            _BulletSection('흔한 실수', lesson.commonMistakes, Icons.error_outline),
          if (lesson.debugTips.isNotEmpty)
            _BulletSection(
              '디버깅 팁',
              lesson.debugTips,
              Icons.bug_report_outlined,
            ),
          if (lesson.performanceNotes.isNotEmpty)
            _BulletSection('성능 노트', lesson.performanceNotes, Icons.speed),
          if (lesson.securityNotes.isNotEmpty)
            _BulletSection('보안 노트', lesson.securityNotes, Icons.security),
          if (lesson.sources.isNotEmpty) ...[
            const SizedBox(height: 16),
            SectionCard(
              title: '출처',
              icon: Icons.link,
              child: Column(
                children: lesson.sources.map((s) {
                  return ListTile(
                    contentPadding: EdgeInsets.zero,
                    title: Text(s.name),
                    subtitle: Text(s.url),
                    trailing: const Icon(Icons.open_in_new, size: 16),
                    onTap: () => launchUrl(Uri.parse(s.url)),
                  );
                }).toList(),
              ),
            ),
          ],
          if (lesson.interviewQuestions.isNotEmpty) ...[
            const SizedBox(height: 16),
            SectionCard(
              title: '스스로 확인할 질문',
              icon: Icons.quiz_outlined,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: lesson.interviewQuestions
                    .map(
                      (q) => Padding(
                        padding: const EdgeInsets.only(bottom: 8),
                        child: Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const Icon(
                              Icons.help_outline,
                              size: 18,
                              color: AppColors.purple,
                            ),
                            const SizedBox(width: 8),
                            Expanded(child: Text(q)),
                          ],
                        ),
                      ),
                    )
                    .toList(),
              ),
            ),
          ],
          if (adjacent.$1 != null || adjacent.$2 != null) ...[
            const SizedBox(height: 24),
            _LessonNavigation(previous: adjacent.$1, next: adjacent.$2),
          ],
        ],
      ),
    );
  }

  (Lesson?, Lesson?) _adjacentLessons(Lesson lesson) {
    final repo = ContentRepository.instance;
    final domainLessons = repo.lessonsByDomain(lesson.domain);
    final idx = domainLessons.indexWhere((l) => l.id == lesson.id);
    if (idx < 0) return (null, null);
    final prev = idx > 0 ? domainLessons[idx - 1] : null;
    final next = idx < domainLessons.length - 1 ? domainLessons[idx + 1] : null;
    return (prev, next);
  }
}

class _LessonNavigation extends StatelessWidget {
  const _LessonNavigation({this.previous, this.next});

  final Lesson? previous;
  final Lesson? next;

  @override
  Widget build(BuildContext context) {
    return Wrap(
      spacing: 12,
      runSpacing: 12,
      children: [
        if (previous != null)
          OutlinedButton.icon(
            onPressed: () => context.go('/lesson/${previous!.id}'),
            icon: const Icon(Icons.arrow_back),
            label: Text(
              '이전: ${previous!.title}',
              overflow: TextOverflow.ellipsis,
            ),
          ),
        if (next != null)
          FilledButton.icon(
            onPressed: () => context.go('/lesson/${next!.id}'),
            icon: const Icon(Icons.arrow_forward),
            label: Text('다음: ${next!.title}', overflow: TextOverflow.ellipsis),
          ),
      ],
    );
  }
}

class _BulletSection extends StatelessWidget {
  const _BulletSection(this.title, this.items, this.icon);

  final String title;
  final List<String> items;
  final IconData icon;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(top: 16),
      child: SectionCard(
        title: title,
        icon: icon,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: items
              .map(
                (item) => Padding(
                  padding: const EdgeInsets.only(bottom: 6),
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text('• ', style: TextStyle(color: AppColors.teal)),
                      Expanded(child: Text(item)),
                    ],
                  ),
                ),
              )
              .toList(),
        ),
      ),
    );
  }
}
