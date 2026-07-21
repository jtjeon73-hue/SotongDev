import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../providers/app_state.dart';
import '../services/content_repository.dart';
import '../theme/app_theme.dart';
import '../widgets/section_card.dart';

class RoadmapScreen extends StatelessWidget {
  const RoadmapScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final roadmaps = ContentRepository.instance.roadmaps;
    final appState = context.watch<AppState>();

    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 960),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('학습 로드맵', style: Theme.of(context).textTheme.headlineMedium),
              const SizedBox(height: 8),
              Text(
                '목표에 맞는 학습 경로를 선택하세요',
                style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                  color: AppColors.textSecondary,
                ),
              ),
              const SizedBox(height: 24),
              if (roadmaps.isEmpty)
                const EmptyContentPlaceholder(
                  message: '로드맵 콘텐츠가 등록되면 여기에 표시됩니다',
                  icon: Icons.map_outlined,
                )
              else
                ...roadmaps.map((roadmap) {
                  final done = roadmap.steps
                      .where((s) => appState.isLessonComplete(s.lessonId))
                      .length;
                  final total = roadmap.steps.length;
                  return Padding(
                    padding: const EdgeInsets.only(bottom: 16),
                    child: SectionCard(
                      title: roadmap.title,
                      subtitle:
                          '${roadmap.audience} · 약 ${roadmap.estimatedWeeks}주',
                      icon: Icons.route,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(roadmap.description),
                          const SizedBox(height: 12),
                          LinearProgressIndicator(
                            value: total == 0 ? 0 : done / total,
                            minHeight: 6,
                            borderRadius: BorderRadius.circular(3),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            '$done / $total 단계 완료',
                            style: Theme.of(context).textTheme.bodySmall,
                          ),
                          const SizedBox(height: 12),
                          ...roadmap.steps.asMap().entries.map((entry) {
                            final step = entry.value;
                            final lesson = ContentRepository.instance
                                .lessonById(step.lessonId);
                            final complete = appState.isLessonComplete(
                              step.lessonId,
                            );
                            return ListTile(
                              contentPadding: EdgeInsets.zero,
                              leading: CircleAvatar(
                                radius: 14,
                                backgroundColor: complete
                                    ? AppColors.success
                                    : AppColors.border,
                                child: Text('${entry.key + 1}'),
                              ),
                              title: Text(lesson?.title ?? step.lessonId),
                              subtitle: step.note == null
                                  ? null
                                  : Text(step.note!),
                              trailing: step.required
                                  ? const Chip(label: Text('필수'))
                                  : null,
                              onTap: lesson == null
                                  ? null
                                  : () => context.go('/lesson/${lesson.id}'),
                            );
                          }),
                        ],
                      ),
                    ),
                  );
                }),
            ],
          ),
        ),
      ),
    );
  }
}
