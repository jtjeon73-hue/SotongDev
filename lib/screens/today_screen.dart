import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../providers/app_state.dart';
import '../services/content_repository.dart';
import '../theme/app_theme.dart';
import '../widgets/section_card.dart';

class TodayScreen extends StatelessWidget {
  const TodayScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    final repo = ContentRepository.instance;
    final now = DateTime.now();
    final goal = appState.settings.dailyGoalMinutes;
    final today = appState.todayStudyMinutes;

    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 800),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('오늘 학습', style: Theme.of(context).textTheme.headlineMedium),
              const SizedBox(height: 24),
              SectionCard(
                title: '오늘의 목표',
                icon: Icons.track_changes,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    LinearProgressIndicator(
                      value: goal == 0 ? 0 : (today / goal).clamp(0, 1),
                      minHeight: 8,
                      borderRadius: BorderRadius.circular(4),
                    ),
                    const SizedBox(height: 8),
                    Text('$today / $goal 분'),
                  ],
                ),
              ),
              const SizedBox(height: 16),
              SectionCard(
                title: '추천 학습',
                icon: Icons.recommend,
                child: appState.reviewSuggestions.isEmpty
                    ? const Text('등록된 레슨이 없습니다')
                    : Column(
                        children: appState.reviewSuggestions.take(5).map((l) {
                          return ListTile(
                            contentPadding: EdgeInsets.zero,
                            title: Text(l.title),
                            subtitle: Text(
                              '${l.estimatedMinutes}분 · ${l.domain.label}',
                            ),
                            trailing: const Icon(Icons.chevron_right),
                            onTap: () => context.go('/lesson/${l.id}'),
                          );
                        }).toList(),
                      ),
              ),
              const SizedBox(height: 16),
              SectionCard(
                title: '오늘의 학습 카드',
                icon: Icons.style_outlined,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    _TodayCard(
                      label: '코드',
                      value: repo.tipLessonForDay(now)?.title ?? '준비 중',
                    ),
                    _TodayCard(
                      label: '용어',
                      value: repo.tipTermForDay(now)?.term ?? '준비 중',
                    ),
                    _TodayCard(
                      label: '명령',
                      value: repo.tipCommandForDay(now)?.command ?? '준비 중',
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _TodayCard extends StatelessWidget {
  const _TodayCard({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        children: [
          SizedBox(
            width: 48,
            child: Text(
              label,
              style: Theme.of(
                context,
              ).textTheme.labelSmall?.copyWith(color: AppColors.teal),
            ),
          ),
          Expanded(child: Text(value)),
        ],
      ),
    );
  }
}
