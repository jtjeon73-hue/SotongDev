import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../services/content_repository.dart';
import '../widgets/difficulty_badge.dart';
import '../widgets/section_card.dart';

class QuizzesScreen extends StatelessWidget {
  const QuizzesScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final quizzes = ContentRepository.instance.quizzes;

    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 900),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('퀴즈', style: Theme.of(context).textTheme.headlineMedium),
              const SizedBox(height: 8),
              Text(
                '개념 확인 · 코드 결과 · 실무 판단 퀴즈',
                style: Theme.of(context).textTheme.bodyMedium,
              ),
              const SizedBox(height: 24),
              if (quizzes.isEmpty)
                const SectionCard(
                  title: '퀴즈 준비 중',
                  icon: Icons.quiz_outlined,
                  child: Text('퀴즈 콘텐츠가 등록되면 여기에 표시됩니다.'),
                )
              else
                ...quizzes.map((q) {
                  return Card(
                    child: ListTile(
                      title: Text(
                        q.question,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                      ),
                      subtitle: Text('${q.domain.label} · ${q.type.label}'),
                      trailing: DifficultyBadge(
                        difficulty: q.difficulty,
                        compact: true,
                      ),
                      onTap: () => context.go('/quiz/${q.id}'),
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
