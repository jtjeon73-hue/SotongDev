import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../models/enums.dart';
import '../providers/app_state.dart';
import '../services/content_repository.dart';
import '../theme/app_theme.dart';
import '../widgets/section_card.dart';

class ProgressScreen extends StatelessWidget {
  const ProgressScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    final repo = ContentRepository.instance;
    final completed = appState.progress.values.where((v) => v).length;
    final total = repo.lessons.length;

    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 960),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('학습 진도', style: Theme.of(context).textTheme.headlineMedium),
              const SizedBox(height: 24),
              SectionCard(
                title: '전체 진행',
                icon: Icons.analytics_outlined,
                child: Row(
                  children: [
                    ProgressRing(
                      percent: appState.overallProgressPercent,
                      size: 80,
                    ),
                    const SizedBox(width: 20),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            '$completed / $total 레슨 완료',
                            style: Theme.of(context).textTheme.titleMedium,
                          ),
                          const SizedBox(height: 8),
                          Text(
                            '이번 주 ${appState.weeklyStudyMinutes}분 학습 · '
                            '오늘 ${appState.todayStudyMinutes}분',
                            style: Theme.of(context).textTheme.bodySmall
                                ?.copyWith(color: AppColors.textSecondary),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 20),
              Text('도메인별 진도', style: Theme.of(context).textTheme.titleLarge),
              const SizedBox(height: 12),
              ...ContentDomain.values.map((domain) {
                final lessons = repo.lessonsByDomain(domain);
                if (lessons.isEmpty) {
                  return ListTile(
                    title: Text(domain.label),
                    subtitle: const Text('콘텐츠 준비 중'),
                    trailing: const Text('0%'),
                  );
                }
                final pct = appState.domainProgress[domain] ?? 0;
                final done = lessons
                    .where((l) => appState.isLessonComplete(l.id))
                    .length;
                return Card(
                  child: ListTile(
                    title: Text(domain.label),
                    subtitle: LinearProgressIndicator(
                      value: pct / 100,
                      minHeight: 6,
                      borderRadius: BorderRadius.circular(3),
                    ),
                    trailing: Text('$done/${lessons.length}'),
                    onTap: () => context.go('/domain/${domain.name}'),
                  ),
                );
              }),
              const SizedBox(height: 20),
              SectionCard(
                title: '퀴즈 결과',
                icon: Icons.quiz_outlined,
                child: appState.quizResults.isEmpty
                    ? const Text('아직 푼 퀴즈가 없습니다')
                    : Column(
                        children: appState.quizResults.entries.map((e) {
                          final quiz = repo.quizById(e.key);
                          return ListTile(
                            contentPadding: EdgeInsets.zero,
                            title: Text(
                              quiz?.question ?? e.key,
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                            ),
                            trailing: Icon(
                              e.value.correct ? Icons.check : Icons.close,
                              color: e.value.correct
                                  ? AppColors.success
                                  : AppColors.error,
                            ),
                          );
                        }).toList(),
                      ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
